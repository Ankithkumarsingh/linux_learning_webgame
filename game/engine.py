"""Core game engine: progression, flags, sandboxes, and safe terminal execution."""

from __future__ import annotations

import hashlib
import hmac
import json
import os
import re
import secrets
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Any

from game.helpers import LevelSpec, VerifyResult


class GameEngine:
    """Manages Chapter 1 progression, sandboxes, terminal state, and verification."""

    def __init__(self, root_dir: Path, levels: dict[int, LevelSpec]) -> None:
        self.root_dir = root_dir.resolve()
        self.levels = levels
        self.state_dir = self.root_dir / ".game_state"
        self.workspaces_dir = self.root_dir / "workspaces"
        self.bin_dir = self.state_dir / "bin"
        self.state_dir.mkdir(parents=True, exist_ok=True)
        self.workspaces_dir.mkdir(parents=True, exist_ok=True)
        self.bin_dir.mkdir(parents=True, exist_ok=True)

        self._secret_key = self._load_or_create_secret()
        self._progress_file = self.state_dir / "progress.json"
        self._sessions: dict[int, dict[str, Any]] = {}
        self._install_wrappers()
        self._ensure_progress_file()

    def _load_or_create_secret(self) -> bytes:
        key_file = self.state_dir / "secret.key"
        if key_file.exists():
            return key_file.read_bytes().strip()
        key = secrets.token_hex(32).encode("ascii")
        key_file.write_bytes(key)
        return key

    def _install_wrappers(self) -> None:
        """Install non-interactive wrappers (like `info`) for web terminal ergonomics."""
        info_wrapper = self.bin_dir / "info"
        info_wrapper.write_text(
            "#!/usr/bin/env bash\n"
            "for arg in \"$@\"; do\n"
            "  if [[ \"$arg\" == \"-o\" || \"$arg\" == \"--output\" ]]; then\n"
            "    exec /usr/bin/info \"$@\"\n"
            "  fi\n"
            "done\n"
            "exec /usr/bin/info --subnodes -o - \"$@\" 2>/dev/null || exec /usr/bin/info \"$@\"\n",
            encoding="utf-8",
        )
        info_wrapper.chmod(0o755)

    def _ensure_progress_file(self) -> None:
        if not self._progress_file.exists():
            self._save_progress({"unlocked_max": 1, "solved": []})

    def _load_progress(self) -> dict[str, Any]:
        try:
            data = json.loads(self._progress_file.read_text(encoding="utf-8"))
            if "unlocked_max" not in data or "solved" not in data:
                raise ValueError("Invalid progress file")
            return data
        except Exception:
            data = {"unlocked_max": 1, "solved": []}
            self._save_progress(data)
            return data

    def _save_progress(self, data: dict[str, Any]) -> None:
        self._progress_file.write_text(json.dumps(data, indent=2), encoding="utf-8")

    def flag_for(self, level_id: int) -> str:
        """Deterministically derive the Bandit-style flag for a level."""
        digest = hmac.new(
            self._secret_key,
            f"ch01:lvl:{level_id:03d}".encode("ascii"),
            hashlib.sha256,
        ).hexdigest()[:10]
        return f"BLP1{{ch01_L{level_id:03d}_{digest}}}"

    def is_unlocked(self, level_id: int) -> bool:
        progress = self._load_progress()
        return level_id <= int(progress["unlocked_max"])

    def list_levels(self) -> dict[str, Any]:
        progress = self._load_progress()
        unlocked_max = int(progress["unlocked_max"])
        solved_set = set(progress["solved"])
        items = []
        for lvl_id in sorted(self.levels):
            spec = self.levels[lvl_id]
            unlocked = lvl_id <= unlocked_max
            items.append(
                {
                    "id": spec.id,
                    "stage": spec.stage,
                    "stage_title": spec.stage_title,
                    "title": spec.title if unlocked else f"Locked Level {spec.id}",
                    "mode": spec.mode,
                    "unlocked": unlocked,
                    "solved": lvl_id in solved_set,
                }
            )
        return {
            "total": len(self.levels),
            "unlocked_max": unlocked_max,
            "solved_count": len(solved_set),
            "levels": items,
        }

    def workdir_for(self, level_id: int) -> Path:
        return (self.workspaces_dir / f"ch01_lvl_{level_id:03d}").resolve()

    def ensure_sandbox(self, level_id: int, reset: bool = False) -> Path:
        if level_id not in self.levels:
            raise KeyError(f"Unknown level {level_id}")
        workdir = self.workdir_for(level_id)
        marker = workdir / ".blp_initialized"
        if reset and workdir.exists():
            shutil.rmtree(workdir)
            self._sessions.pop(level_id, None)
        if not marker.exists():
            workdir.mkdir(parents=True, exist_ok=True)
            spec = self.levels[level_id]
            spec.setup_fn(workdir, self.flag_for(level_id))
            marker.write_text("ok\n", encoding="utf-8")
        return workdir

    def _get_session(self, level_id: int, workdir: Path) -> dict[str, Any]:
        sess = self._sessions.get(level_id)
        if sess is None:
            sess = {
                "cwd": workdir,
                "env": {
                    "HOME": str(workdir),
                    "MANPAGER": "cat",
                    "PAGER": "cat",
                    "TERM": "xterm-256color",
                    "PATH": f"{self.bin_dir}:/usr/local/bin:/usr/bin:/bin",
                },
            }
            self._sessions[level_id] = sess
        return sess

    def list_files(self, level_id: int) -> list[dict[str, Any]]:
        workdir = self.ensure_sandbox(level_id)
        files = []
        for path in sorted(workdir.rglob("*")):
            if path.name == ".blp_initialized":
                continue
            rel = path.relative_to(workdir).as_posix()
            is_dir = path.is_dir()
            is_exec = (not is_dir) and os.access(path, os.X_OK)
            size = 0 if is_dir else (path.stat().st_size if not path.is_symlink() else 0)
            files.append(
                {
                    "path": rel,
                    "is_dir": is_dir,
                    "is_symlink": path.is_symlink(),
                    "is_exec": is_exec,
                    "size": size,
                }
            )
        return files

    def get_level_detail(self, level_id: int) -> dict[str, Any]:
        if level_id not in self.levels:
            raise KeyError("Unknown level")
        if not self.is_unlocked(level_id):
            raise PermissionError("Level is locked. Solve the previous level first.")
        spec = self.levels[level_id]
        workdir = self.ensure_sandbox(level_id)
        progress = self._load_progress()
        sess = self._get_session(level_id, workdir)
        rel_cwd = self._display_cwd(workdir, sess["cwd"])
        return {
            "id": spec.id,
            "stage": spec.stage,
            "stage_title": spec.stage_title,
            "title": spec.title,
            "mode": spec.mode,
            "goal": spec.goal,
            "commands": spec.commands,
            "book_ref": spec.book_ref,
            "hint": spec.hint,
            "starter_files": spec.starter_files,
            "has_verify": spec.verify_fn is not None,
            "solved": spec.id in set(progress["solved"]),
            "cwd": rel_cwd,
            "files": self.list_files(level_id),
        }

    def _display_cwd(self, workdir: Path, cwd: Path) -> str:
        try:
            rel = cwd.resolve().relative_to(workdir.resolve()).as_posix()
            return "~" if rel == "." else f"~/{rel}"
        except ValueError:
            return "~"

    def _safe_sandbox_path(self, workdir: Path, rel_path: str) -> Path:
        clean = rel_path.strip().lstrip("/")
        if not clean:
            raise ValueError("Empty path")
        target = (workdir / clean).resolve()
        if not target.is_relative_to(workdir.resolve()):
            raise PermissionError("Path escapes level sandbox")
        if target.name == ".blp_initialized":
            raise PermissionError("Reserved internal marker")
        return target

    def read_file(self, level_id: int, rel_path: str) -> dict[str, Any]:
        if not self.is_unlocked(level_id):
            raise PermissionError("Level is locked")
        workdir = self.ensure_sandbox(level_id)
        target = self._safe_sandbox_path(workdir, rel_path)
        if not target.exists() or target.is_dir():
            raise FileNotFoundError(f"File not found: {rel_path}")
        raw = target.read_bytes()
        if b"\x00" in raw[:4096]:
            return {"path": rel_path, "binary": True, "content": f"[Binary file: {len(raw)} bytes]"}
        return {"path": rel_path, "binary": False, "content": raw.decode("utf-8", errors="replace")}

    def write_file(self, level_id: int, rel_path: str, content: str) -> dict[str, Any]:
        if not self.is_unlocked(level_id):
            raise PermissionError("Level is locked")
        workdir = self.ensure_sandbox(level_id)
        target = self._safe_sandbox_path(workdir, rel_path)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
        return {"ok": True, "files": self.list_files(level_id)}

    def _check_command_safety(self, command: str, workdir: Path, cwd: Path) -> str | None:
        """Prevent reading game source/state files or escaping workdir."""
        blocked_roots = [
            str(self.root_dir / "game"),
            str(self.root_dir / "web"),
            str(self.root_dir / "tests"),
            str(self.root_dir / "server.py"),
            str(self.state_dir),
            "ch01_lvl_",
        ]
        for token in blocked_roots:
            if token in command:
                return f"Sandbox policy: access to '{token}' is restricted."
        # Block obvious upward traversal that escapes workdir
        if ".." in command:
            for part in re.split(r"[\s;|&><'\"=]+", command):
                if ".." in part and not part.startswith("-"):
                    candidate = (cwd / part).resolve()
                    if not candidate.is_relative_to(workdir.resolve()):
                        return "Sandbox policy: cannot traverse outside your level home (~)."
        return None

    def exec_command(self, level_id: int, command: str) -> dict[str, Any]:
        if not self.is_unlocked(level_id):
            raise PermissionError("Level is locked")
        workdir = self.ensure_sandbox(level_id)
        sess = self._get_session(level_id, workdir)
        cwd: Path = sess["cwd"]
        if not cwd.exists():
            cwd = workdir
            sess["cwd"] = workdir

        cmd = command.strip()
        if not cmd:
            return {
                "stdout": "",
                "stderr": "",
                "exit_code": 0,
                "cwd": self._display_cwd(workdir, cwd),
                "files": self.list_files(level_id),
            }

        violation = self._check_command_safety(cmd, workdir, cwd)
        if violation:
            return {
                "stdout": "",
                "stderr": violation + "\n",
                "exit_code": 1,
                "cwd": self._display_cwd(workdir, cwd),
                "files": self.list_files(level_id),
            }

        # Run inside bash while capturing updated cwd & selected env vars
        with tempfile.NamedTemporaryFile(mode="w+", delete=False) as state_tmp:
            state_path = Path(state_tmp.name)

        wrapped = (
            f"{cmd}\n"
            f"__blp_rc=$?\n"
            f"pwd > {state_path!s}\n"
            f"printf 'PATH=%s\\n' \"$PATH\" >> {state_path!s}\n"
            f"printf 'LD_LIBRARY_PATH=%s\\n' \"${{LD_LIBRARY_PATH:-}}\" >> {state_path!s}\n"
            f"printf 'MANPATH=%s\\n' \"${{MANPATH:-}}\" >> {state_path!s}\n"
            f"exit $__blp_rc\n"
        )
        env = os.environ.copy()
        env.update(sess["env"])

        try:
            res = subprocess.run(
                ["/bin/bash", "-c", wrapped],
                cwd=str(cwd),
                env=env,
                capture_output=True,
                text=True,
                timeout=6,
            )
            stdout, stderr, rc = res.stdout, res.stderr, res.returncode
        except subprocess.TimeoutExpired:
            stdout, stderr, rc = "", "Command timed out after 6 seconds.\n", 124
        finally:
            if state_path.exists():
                lines = state_path.read_text(encoding="utf-8", errors="replace").splitlines()
                state_path.unlink(missing_ok=True)
                if lines:
                    new_cwd = Path(lines[0]).resolve()
                    if new_cwd.is_relative_to(workdir.resolve()) and new_cwd.is_dir():
                        sess["cwd"] = new_cwd
                    for kv in lines[1:]:
                        if "=" in kv:
                            k, v = kv.split("=", 1)
                            if v:
                                sess["env"][k] = v
                            else:
                                sess["env"].pop(k, None)

        return {
            "stdout": stdout,
            "stderr": stderr,
            "exit_code": rc,
            "cwd": self._display_cwd(workdir, sess["cwd"]),
            "files": self.list_files(level_id),
        }

    def verify_level(self, level_id: int) -> dict[str, Any]:
        if not self.is_unlocked(level_id):
            raise PermissionError("Level is locked")
        spec = self.levels[level_id]
        if spec.verify_fn is None:
            return {
                "passed": False,
                "message": "This is an Investigation level. Find the BLP1{...} flag in your terminal and submit it below!",
                "flag": None,
            }
        workdir = self.ensure_sandbox(level_id)
        flag = self.flag_for(level_id)
        result: VerifyResult = spec.verify_fn(workdir, flag)
        if result.passed:
            return {
                "passed": True,
                "message": result.message,
                "flag": flag,
            }
        return {"passed": False, "message": result.message, "flag": None}

    def submit_flag(self, level_id: int, submitted: str) -> dict[str, Any]:
        if not self.is_unlocked(level_id):
            raise PermissionError("Level is locked")
        expected = self.flag_for(level_id)
        if hmac.compare_digest(submitted.strip(), expected):
            progress = self._load_progress()
            solved = set(progress["solved"])
            solved.add(level_id)
            next_id = min(len(self.levels), level_id + 1)
            unlocked_max = max(int(progress["unlocked_max"]), next_id if level_id < len(self.levels) else level_id)
            self._save_progress({"unlocked_max": unlocked_max, "solved": sorted(solved)})
            has_next = level_id < len(self.levels)
            return {
                "correct": True,
                "message": f"Correct! Level {level_id} solved." + (f" Level {level_id + 1} is now unlocked!" if has_next else " You completed all 100 levels of Chapter 1!"),
                "unlocked_max": unlocked_max,
                "next_level": level_id + 1 if has_next else None,
            }
        return {
            "correct": False,
            "message": "Incorrect flag. Keep investigating or check the level goal!",
            "unlocked_max": self._load_progress()["unlocked_max"],
            "next_level": None,
        }

    def reset_progress(self) -> dict[str, Any]:
        """Reset all progress back to Level 1."""
        self._save_progress({"unlocked_max": 1, "solved": []})
        if self.workspaces_dir.exists():
            shutil.rmtree(self.workspaces_dir)
            self.workspaces_dir.mkdir(parents=True, exist_ok=True)
        self._sessions.clear()
        return self.list_levels()
