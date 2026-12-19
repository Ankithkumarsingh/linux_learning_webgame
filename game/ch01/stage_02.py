"""Stage 2 (Levels 11-20): Linux Programs — Executables, Scripts, Permissions & PATH."""

from __future__ import annotations

from pathlib import Path

from game.helpers import LevelSpec, VerifyResult, compile_c, make_executable, verify_binary_output, write_files

STAGE = 2
STAGE_TITLE = "Linux Programs, Scripts & PATH"


def _setup_11(w: Path, flag: str) -> None:
    write_files(
        w,
        {
            "mystery_a": "Just some plain ASCII text.\n",
            "mystery_b": f"#!/bin/sh\necho 'Script says: {flag}'\n",
            "mystery_c.c": '#include <stdio.h>\nint main(void){ puts("Compiled ELF decoy"); return 0; }\n',
        },
        executable={"mystery_b"},
    )
    compile_c(w, ["mystery_c.c"], output="mystery_c")
    (w / "mystery_c.c").unlink()


def _setup_12(w: Path, flag: str) -> None:
    write_files(
        w,
        {
            "vault.c": f'#include <stdio.h>\nint main(void) {{ printf("Unlocked via ./vault: %s\\n", "{flag}"); return 0; }}\n',
            "README": "Try typing `vault` vs `./vault`. Notice why `.` is not in PATH by default!\n",
        },
    )
    compile_c(w, ["vault.c"], output="vault")
    (w / "vault.c").unlink()


def _setup_13(w: Path, flag: str) -> None:
    write_files(
        w,
        {
            "check_me": f"#!/bin/sh\necho 'Flag from shell script: {flag}'\n",
            "decoy_bin.c": '#include <stdio.h>\nint main(void){ puts("I am a compiled ELF binary, not a script."); return 0; }\n',
        },
        executable={"check_me"},
    )
    compile_c(w, ["decoy_bin.c"], output="decoy_bin")
    (w / "decoy_bin.c").unlink()


def _setup_14(w: Path, flag: str) -> None:
    write_files(
        w,
        {
            "unlock_script": f"#!/bin/sh\necho 'Executed! {flag}'\n",
        },
    )


def _setup_15(w: Path, flag: str) -> None:
    write_files(
        w,
        {
            "bin_first/probe": "#!/bin/sh\necho 'Shadowed! Wrong directory.'\n",
            "bin_second/probe": f"#!/bin/sh\necho 'Direct path worked: {flag}'\n",
            "README": "Compare `PATH=./bin_first:./bin_second:$PATH which probe` vs running `./bin_second/probe` directly.\n",
        },
        executable={"bin_first/probe", "bin_second/probe"},
    )


def _setup_16(w: Path, flag: str) -> None:
    write_files(
        w,
        {
            "dir_a/gatekeeper": "#!/bin/sh\necho 'Wrong gatekeeper in dir_a!'\n",
            "dir_b/gatekeeper": f"#!/bin/sh\necho 'Right gatekeeper in dir_b: {flag}'\n",
            "run_check.sh": "#!/bin/sh\n# Run gatekeeper by name after exporting dir_b BEFORE dir_a in PATH\ngatekeeper\n",
        },
        executable={"dir_a/gatekeeper", "dir_b/gatekeeper", "run_check.sh"},
    )


def _setup_17(w: Path, flag: str) -> None:
    write_files(
        w,
        {
            "tools/secret_tool": f"#!/bin/sh\necho 'PATH colon separator mastered: {flag}'\n",
            "NOTE": "Linux separates PATH entries with ':' (colon), unlike Windows ';'. Add ./tools to PATH and run `secret_tool`.\n",
        },
        executable={"tools/secret_tool"},
    )


def _setup_18(w: Path, flag: str) -> None:
    write_files(
        w,
        {
            "alpha/beta/gamma/beacon": f"#!/bin/sh\necho 'Forward-slash path resolved: {flag}'\n",
            "broken_runner.sh": "#!/bin/sh\n# Windows-style backslashes fail on Linux!\n.\\alpha\\beta\\gamma\\beacon\n",
        },
        executable={"alpha/beta/gamma/beacon", "broken_runner.sh"},
    )


def _verify_18(w: Path, flag: str) -> VerifyResult:
    return verify_binary_output(w, "broken_runner.sh", expected_substring=flag)


def _setup_19(w: Path, flag: str) -> None:
    write_files(
        w,
        {
            "fhs/bin/sh_note": "Essential boot binaries live in /bin\n",
            "fhs/usr/bin/cc_note": "Standard user & dev tools live in /usr/bin\n",
            "fhs/usr/local/bin/local_note": "Host-specific locally compiled apps live in /usr/local/bin\n",
            "fhs/sbin/admin_note": "Root system admin binaries live in /sbin and /usr/sbin\n",
            "fhs/opt/vendor/secret.txt": f"Third-party & optional packages live under /opt -> {flag}\n",
        },
    )


def _setup_20(w: Path, flag: str) -> None:
    write_files(
        w,
        {
            "caller.sh": "#!/bin/sh\n./greeter\n",
            "greeter": "#!/bin/sh\necho 'OLD_SHELL_GREETER'\n",
            "SPEC.txt": (
                "Book insight (p. 5): In Linux, you can replace a script with a compiled C executable\n"
                "of the exact same name without affecting callers!\n"
                "Replace `./greeter` with a compiled C binary that prints: READY_FROM_C\n"
            ),
        },
        executable={"caller.sh", "greeter"},
    )


def _verify_20(w: Path, flag: str) -> VerifyResult:
    greeter = w / "greeter"
    if not greeter.exists():
        return VerifyResult(False, "./greeter is missing.")
    raw = greeter.read_bytes()
    if not raw.startswith(b"\x7fELF"):
        return VerifyResult(False, "./greeter must be a compiled ELF binary (compiled with gcc -o greeter ...), not a shell script!")
    return verify_binary_output(w, "caller.sh", expected_exact="READY_FROM_C")


LEVELS: list[LevelSpec] = [
    LevelSpec(
        id=11, stage=STAGE, stage_title=STAGE_TITLE,
        title="No Extensions Required", mode="investigate",
        goal="Linux doesn't need `.exe` or `.sh` extensions. Inspect `mystery_a`, `mystery_b`, and `mystery_c` using `file`, then run the shell script.",
        commands=["file", "cat", "./mystery_b"],
        book_ref="Ch 1: Linux Programs (p. 5)",
        hint="Run `file mystery_*`, then execute `./mystery_b`.",
        setup_fn=_setup_11,
    ),
    LevelSpec(
        id=12, stage=STAGE, stage_title=STAGE_TITLE,
        title="Why `./program` Matters", mode="investigate",
        goal="Run the compiled `vault` executable in your current directory. Notice why typing `vault` alone returns `command not found` unless `.` is in `PATH`.",
        commands=["ls -l", "./vault", "echo $PATH"],
        book_ref="Ch 1: Your First Linux C Program — How It Works (p. 8)",
        hint="Type `./vault` in the terminal.",
        setup_fn=_setup_12,
    ),
    LevelSpec(
        id=13, stage=STAGE, stage_title=STAGE_TITLE,
        title="Scripts vs Compiled Executables", mode="investigate",
        goal="One of `check_me` or `decoy_bin` is an interpreted script (`#!/bin/sh`), and the other is a compiled ELF binary. Identify and run the script.",
        commands=["file", "head", "./check_me"],
        book_ref="Ch 1: Linux Programs (p. 5)",
        hint="Run `file check_me decoy_bin`, then `./check_me`.",
        setup_fn=_setup_13,
    ),
    LevelSpec(
        id=14, stage=STAGE, stage_title=STAGE_TITLE,
        title="The Execute Permission Bit", mode="investigate",
        goal="`unlock_script` lacks execute permission (`+x`). Use `chmod` to make it runnable, then execute it.",
        commands=["ls -l", "chmod +x", "./unlock_script"],
        book_ref="Ch 1: Linux Programs (p. 5)",
        hint="Run `chmod +x unlock_script && ./unlock_script`.",
        setup_fn=_setup_14,
    ),
    LevelSpec(
        id=15, stage=STAGE, stage_title=STAGE_TITLE,
        title="PATH Shadowing & `which`", mode="investigate",
        goal="Two `probe` executables exist in `bin_first/` and `bin_second/`. Inspect both and run the one in `bin_second/`.",
        commands=["ls", "which", "./bin_second/probe"],
        book_ref="Ch 1: Linux Programs & PATH (pp. 5–6, 8)",
        hint="Run `./bin_second/probe`.",
        setup_fn=_setup_15,
    ),
    LevelSpec(
        id=16, stage=STAGE, stage_title=STAGE_TITLE,
        title="PATH Directory Precedence", mode="investigate",
        goal="Update `PATH` in your shell so `dir_b` is searched BEFORE `dir_a`, then run `./run_check.sh` (which calls `gatekeeper` by bare name).",
        commands=["export PATH=...", "echo $PATH", "./run_check.sh"],
        book_ref="Ch 1: Linux Programs — PATH Search Order (pp. 6, 8)",
        hint="Run `export PATH=\"$PWD/dir_b:$PWD/dir_a:$PATH\"` and then `./run_check.sh`.",
        setup_fn=_setup_16,
    ),
    LevelSpec(
        id=17, stage=STAGE, stage_title=STAGE_TITLE,
        title="Colon Separators in PATH", mode="investigate",
        goal="Add `./tools` to your `PATH` using `:` (colon) and invoke `secret_tool` directly without `./`.",
        commands=["export PATH=$PATH:...", "secret_tool"],
        book_ref="Ch 1: Linux Programs — PATH Syntax (p. 6)",
        hint="Run `export PATH=\"$PATH:$PWD/tools\" && secret_tool`.",
        setup_fn=_setup_17,
    ),
    LevelSpec(
        id=18, stage=STAGE, stage_title=STAGE_TITLE,
        title="Forward Slashes vs Backslashes", mode="hybrid",
        goal="Fix `broken_runner.sh` so it uses Linux forward slashes (`/`) instead of Windows backslashes (`\\`) to run `beacon`, then run Gatekeeper Verify.",
        commands=["cat", "./broken_runner.sh"],
        book_ref="Ch 1: Linux Programs — Directory Separators (p. 6)",
        hint="Edit `broken_runner.sh` to call `./alpha/beta/gamma/beacon`.",
        setup_fn=_setup_18,
        verify_fn=_verify_18,
        starter_files=["broken_runner.sh"],
    ),
    LevelSpec(
        id=19, stage=STAGE, stage_title=STAGE_TITLE,
        title="Standard Binary Directories", mode="investigate",
        goal="Explore the simulated `fhs/` tree (`/bin`, `/usr/bin`, `/usr/local/bin`, `/sbin`, `/opt`). Find the third-party optional package secret under `fhs/opt/`.",
        commands=["ls", "find", "cat"],
        book_ref="Ch 1: Linux Programs & Applications (pp. 6, 8)",
        hint="Run `cat fhs/opt/vendor/secret.txt`.",
        setup_fn=_setup_19,
    ),
    LevelSpec(
        id=20, stage=STAGE, stage_title=STAGE_TITLE,
        title="Stage 2 Checkpoint: Drop-in C Replacement", mode="build",
        goal="Replace the shell script `greeter` with a compiled C executable named `greeter` that prints `READY_FROM_C` (followed by a newline) so `caller.sh` works unchanged!",
        commands=["gcc -o greeter ...", "./caller.sh", "file greeter"],
        book_ref="Ch 1: Linux Programs (p. 5)",
        hint="Create `greeter.c` printing `READY_FROM_C\\n`, compile with `gcc -o greeter greeter.c`, and test `./caller.sh`.",
        setup_fn=_setup_20,
        verify_fn=_verify_20,
        starter_files=["SPEC.txt", "caller.sh", "greeter"],
    ),
]
