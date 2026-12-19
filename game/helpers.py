"""Shared helpers for setting up and verifying Chapter 1 level sandboxes."""

from __future__ import annotations

import os
import stat
import subprocess
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable


@dataclass
class VerifyResult:
    passed: bool
    message: str


@dataclass
class LevelSpec:
    id: int
    stage: int
    stage_title: str
    title: str
    mode: str  # "investigate", "build", or "hybrid"
    goal: str
    commands: list[str]
    book_ref: str
    hint: str
    setup_fn: Callable[[Path, str], None]
    verify_fn: Callable[[Path, str], VerifyResult] | None = None
    starter_files: list[str] = field(default_factory=list)


def write_files(workdir: Path, files: dict[str, str], executable: set[str] | None = None) -> None:
    """Create text files relative to workdir, optionally marking some executable."""
    executable = executable or set()
    for rel_path, content in files.items():
        target = workdir / rel_path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
        if rel_path in executable:
            make_executable(target)


def make_executable(path: Path) -> None:
    """Add owner/group/other execute bits to a file."""
    mode = path.stat().st_mode
    path.chmod(mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)


def run_tool(
    cmd: list[str],
    cwd: Path,
    env: dict[str, str] | None = None,
    stdin_data: str | None = None,
    timeout: int = 8,
) -> subprocess.CompletedProcess[str]:
    """Run a toolchain or verification command safely inside cwd."""
    full_env = os.environ.copy()
    if env:
        full_env.update(env)
    return subprocess.run(
        cmd,
        cwd=str(cwd),
        env=full_env,
        input=stdin_data,
        capture_output=True,
        text=True,
        timeout=timeout,
    )


def compile_c(
    workdir: Path,
    sources: list[str],
    output: str | None = None,
    flags: list[str] | None = None,
) -> subprocess.CompletedProcess[str]:
    """Compile C sources using gcc inside workdir."""
    cmd = ["gcc"]
    if flags:
        cmd.extend(flags)
    if output:
        cmd.extend(["-o", output])
    cmd.extend(sources)
    return run_tool(cmd, workdir)


def build_object(workdir: Path, source: str, extra_flags: list[str] | None = None) -> None:
    """Compile a single .c file into a .o object file during level setup."""
    cmd = ["gcc", "-c", *(extra_flags or []), source]
    res = run_tool(cmd, workdir)
    if res.returncode != 0:
        raise RuntimeError(f"Setup compile failed for {source}: {res.stderr}")


def build_static_lib(workdir: Path, lib_name: str, objects: list[str]) -> None:
    """Archive object files into lib<name>.a during level setup."""
    archive = f"lib{lib_name}.a" if not lib_name.endswith(".a") else lib_name
    res = run_tool(["ar", "crs", archive, *objects], workdir)
    if res.returncode != 0:
        raise RuntimeError(f"Setup ar failed for {archive}: {res.stderr}")


def build_shared_lib(
    workdir: Path,
    lib_name: str,
    sources: list[str],
    out_rel: str | None = None,
) -> None:
    """Compile C sources into a shared library lib<name>.so during level setup."""
    out = out_rel or (f"lib{lib_name}.so" if not lib_name.endswith(".so") else lib_name)
    out_path = workdir / out
    out_path.parent.mkdir(parents=True, exist_ok=True)
    res = run_tool(["gcc", "-fPIC", "-shared", "-o", out, *sources], workdir)
    if res.returncode != 0:
        raise RuntimeError(f"Setup shared lib failed for {out}: {res.stderr}")


def verify_binary_output(
    workdir: Path,
    rel_bin: str,
    expected_substring: str | None = None,
    expected_exact: str | None = None,
    expected_code: int = 0,
    stdin_data: str | None = None,
    env: dict[str, str] | None = None,
    args: list[str] | None = None,
) -> VerifyResult:
    """Check that an executable exists, runs cleanly, and matches expected output/exit code."""
    target = workdir / rel_bin
    if not target.exists():
        return VerifyResult(False, f"Expected executable '{rel_bin}' does not exist yet.")
    if not os.access(target, os.X_OK):
        return VerifyResult(False, f"'{rel_bin}' exists, but it is not executable (check chmod +x or compilation).")
    try:
        res = run_tool([str(target), *(args or [])], workdir, env=env, stdin_data=stdin_data)
    except subprocess.TimeoutExpired:
        return VerifyResult(False, f"Running '{rel_bin}' timed out.")
    except OSError as exc:
        return VerifyResult(False, f"Could not execute '{rel_bin}': {exc}")

    if res.returncode != expected_code:
        return VerifyResult(
            False,
            f"'{rel_bin}' exited with code {res.returncode} (expected {expected_code}).\nstderr: {res.stderr.strip()}",
        )
    out = res.stdout.strip()
    if expected_exact is not None and out != expected_exact:
        return VerifyResult(False, f"Output mismatch.\nExpected: {expected_exact!r}\nGot:      {out!r}")
    if expected_substring is not None and expected_substring not in res.stdout:
        return VerifyResult(False, f"Expected output to contain {expected_substring!r}, got:\n{res.stdout}")
    return VerifyResult(True, f"Verified '{rel_bin}'! Output:\n{res.stdout.strip()}")


def nm_symbols(workdir: Path, rel_path: str) -> dict[str, str]:
    """Return a mapping of symbol_name -> nm_type for an object, archive, or binary."""
    res = run_tool(["nm", rel_path], workdir)
    if res.returncode != 0:
        return {}
    syms: dict[str, str] = {}
    for line in res.stdout.splitlines():
        parts = line.split()
        if len(parts) >= 2:
            sym_type, sym_name = parts[-2], parts[-1]
            syms[sym_name] = sym_type
    return syms


def ldd_output(workdir: Path, rel_bin: str, env: dict[str, str] | None = None) -> str:
    """Return ldd output for a binary."""
    res = run_tool(["ldd", rel_bin], workdir, env=env)
    return res.stdout + res.stderr
