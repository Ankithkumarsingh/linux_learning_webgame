"""Stage 3 (Levels 21-30): C Compiler (gcc/cc/c89), a.out, Exit Codes & Build Stages."""

from __future__ import annotations

from pathlib import Path

from game.helpers import LevelSpec, VerifyResult, compile_c, run_tool, verify_binary_output, write_files

STAGE = 3
STAGE_TITLE = "The C Compiler & Build Stages"


def _setup_21(w: Path, flag: str) -> None:
    write_files(
        w,
        {
            "heritage.c": (
                "#include <stdio.h>\n"
                "int main(void) {\n"
                f'    printf("1969 PDP-7 asm -> 1973 C kernel rewrite: %s\\n", "{flag}");\n'
                "    return 0;\n"
                "}\n"
            )
        },
    )


def _setup_22(w: Path, flag: str) -> None:
    write_files(
        w,
        {
            "mystery.c": (
                "#include <stdio.h>\n"
                "int main(void) {\n"
                f'    printf("Assembler output default: %s\\n", "{flag}");\n'
                "    return 0;\n"
                "}\n"
            )
        },
    )


def _verify_22(w: Path, flag: str) -> VerifyResult:
    return verify_binary_output(w, "a.out", expected_substring=flag)


def _setup_23(w: Path, flag: str) -> None:
    write_files(
        w,
        {
            "greet.c": (
                "#include <stdio.h>\n"
                "#include <stdlib.h>\n"
                "int main(void) {\n"
                '    printf("Named executable beacon online\\n");\n'
                "    exit(0);\n"
                "}\n"
            )
        },
    )


def _verify_23(w: Path, flag: str) -> VerifyResult:
    return verify_binary_output(w, "beacon", expected_exact="Named executable beacon online")


def _setup_24(w: Path, flag: str) -> None:
    write_files(
        w,
        {
            "TASK.txt": (
                "Write hello.c (book p. 7) including <stdio.h> and <stdlib.h>,\n"
                'printing exactly "Hello World" followed by a newline, and calling exit(0).\n'
                "Compile it to ./hello\n"
            )
        },
    )


def _verify_24(w: Path, flag: str) -> VerifyResult:
    src = w / "hello.c"
    if not src.exists():
        return VerifyResult(False, "Create hello.c first.")
    text = src.read_text(encoding="utf-8")
    if "<stdio.h>" not in text or "<stdlib.h>" not in text:
        return VerifyResult(False, "Include both <stdio.h> and <stdlib.h> as shown in Chapter 1 (p. 7).")
    return verify_binary_output(w, "hello", expected_exact="Hello World")


def _setup_25(w: Path, flag: str) -> None:
    write_files(
        w,
        {
            "broken.c": (
                "/* Missing standard headers! Fix and compile to ./fixed */\n"
                "int main(void) {\n"
                '    printf("Headers restored!\\n");\n'
                "    exit(EXIT_SUCCESS);\n"
                "}\n"
            )
        },
    )


def _verify_25(w: Path, flag: str) -> VerifyResult:
    src = w / "broken.c"
    if not src.exists():
        return VerifyResult(False, "broken.c missing.")
    res = compile_c(w, ["broken.c"], output="fixed_check", flags=["-Wall", "-Werror"])
    if res.returncode != 0:
        return VerifyResult(False, f"broken.c still fails strict compilation (-Wall -Werror):\n{res.stderr}")
    (w / "fixed_check").unlink(missing_ok=True)
    return verify_binary_output(w, "fixed", expected_exact="Headers restored!")


def _setup_26(w: Path, flag: str) -> None:
    write_files(
        w,
        {
            "TASK.txt": (
                "Write status_check.c and compile it to ./status_check:\n"
                "- If run with no arguments (argc < 2), return EXIT_FAILURE (1).\n"
                "- If run with any argument (argc >= 2), return 42.\n"
            )
        },
    )


def _verify_26(w: Path, flag: str) -> VerifyResult:
    r1 = verify_binary_output(w, "status_check", expected_code=1)
    if not r1.passed:
        return VerifyResult(False, f"With no args: {r1.message}")
    r2 = verify_binary_output(w, "status_check", expected_code=42, args=["go"])
    if not r2.passed:
        return VerifyResult(False, f"With 1 arg: {r2.message}")
    return VerifyResult(True, "Exit codes 1 and 42 verified!")


def _setup_27(w: Path, flag: str) -> None:
    mid = len(flag) // 2
    p1, p2 = flag[:mid], flag[mid:]
    write_files(
        w,
        {
            "secret_macro.c": (
                "#define PART_ONE \"" + p1 + "\"\n"
                "#define PART_TWO \"" + p2 + "\"\n"
                "#define COMBINE(a, b) a b\n"
                "const char *hidden = COMBINE(PART_ONE, PART_TWO);\n"
            )
        },
    )


def _setup_28(w: Path, flag: str) -> None:
    write_files(
        w,
        {
            "puzzle.c": (
                "#include <stdio.h>\n"
                "int main(void) {\n"
                f'    puts("{flag}");\n'
                "    return 0;\n"
                "}\n"
            )
        },
    )


def _verify_28(w: Path, flag: str) -> VerifyResult:
    asm = w / "puzzle.s"
    if not asm.exists():
        return VerifyResult(False, "Run `gcc -S puzzle.c` to generate puzzle.s.")
    content = asm.read_text(encoding="utf-8", errors="replace")
    if ".string" in content or ".asciz" in content:
        return VerifyResult(True, f"Assembly generated! Look inside puzzle.s for the flag: {flag}")
    return VerifyResult(False, "puzzle.s does not look like valid gcc -S assembly output.")


def _setup_29(w: Path, flag: str) -> None:
    write_files(
        w,
        {
            "module.c": (
                "#include <stdio.h>\n"
                "/* Note: no main() function here! */\n"
                "void ping(void) {\n"
                '    printf("module ping\\n");\n'
                "}\n"
            )
        },
    )


def _verify_29(w: Path, flag: str) -> VerifyResult:
    obj = w / "module.o"
    if not obj.exists():
        return VerifyResult(False, "Run `gcc -c module.c` to produce module.o without linking.")
    res = run_tool(["file", "module.o"], w)
    if "relocatable" not in res.stdout.lower():
        return VerifyResult(False, f"module.o is not a relocatable object file: {res.stdout}")
    return VerifyResult(True, "Relocatable object file module.o verified!")


def _setup_30(w: Path, flag: str) -> None:
    write_files(
        w,
        {
            "pipeline.c": (
                "#include <stdio.h>\n"
                '#define STAGE_MSG "PIPELINE_OK"\n'
                "int main(void) {\n"
                '    printf("%s\\n", STAGE_MSG);\n'
                "    return 0;\n"
                "}\n"
            ),
            "TASK.txt": (
                "Walk pipeline.c through every GCC stage manually:\n"
                "1. Preprocess: gcc -E pipeline.c -o pipeline.i\n"
                "2. Compile to assembly: gcc -S pipeline.i -o pipeline.s\n"
                "3. Assemble to object: gcc -c pipeline.s -o pipeline.o\n"
                "4. Link executable: gcc -o pipeline pipeline.o\n"
            ),
        },
    )


def _verify_30(w: Path, flag: str) -> VerifyResult:
    for ext in ("pipeline.i", "pipeline.s", "pipeline.o"):
        if not (w / ext).exists():
            return VerifyResult(False, f"Missing intermediate file {ext}.")
    return verify_binary_output(w, "pipeline", expected_exact="PIPELINE_OK")


LEVELS: list[LevelSpec] = [
    LevelSpec(
        id=21, stage=STAGE, stage_title=STAGE_TITLE,
        title="C Heritage & Compiler Commands", mode="investigate",
        goal="Inspect which compiler aliases (`gcc`, `cc`, `c89`) exist on the system, then compile and run `heritage.c` to get the flag.",
        commands=["which gcc cc c89", "cc -o heritage heritage.c", "./heritage"],
        book_ref="Ch 1: Programming Linux & The C Compiler (pp. 5, 7)",
        hint="Run `cc -o heritage heritage.c && ./heritage`.",
        setup_fn=_setup_21,
    ),
    LevelSpec(
        id=22, stage=STAGE, stage_title=STAGE_TITLE,
        title="The Default `a.out` Binary", mode="hybrid",
        goal="Compile `mystery.c` WITHOUT passing `-o`, execute the default output `./a.out`, and click Gatekeeper Verify (or submit the printed flag).",
        commands=["gcc mystery.c", "ls -l", "./a.out"],
        book_ref="Ch 1: Your First Linux C Program — a.out (p. 8)",
        hint="Run `gcc mystery.c && ./a.out`.",
        setup_fn=_setup_22,
        verify_fn=_verify_22,
        starter_files=["mystery.c"],
    ),
    LevelSpec(
        id=23, stage=STAGE, stage_title=STAGE_TITLE,
        title="Naming Output with `-o`", mode="build",
        goal="Compile `greet.c` into an executable explicitly named `beacon` using `-o`, then run Gatekeeper Verify.",
        commands=["gcc -o beacon greet.c", "./beacon"],
        book_ref="Ch 1: Your First Linux C Program (p. 7)",
        hint="Run `gcc -o beacon greet.c`.",
        setup_fn=_setup_23,
        verify_fn=_verify_23,
        starter_files=["greet.c"],
    ),
    LevelSpec(
        id=24, stage=STAGE, stage_title=STAGE_TITLE,
        title="Your First Linux C Program (Book Ex.)", mode="build",
        goal="Write `hello.c` from Chapter 1 (including `<stdio.h>` and `<stdlib.h>`, calling `printf(\"Hello World\\n\")` and `exit(0)`), and compile it to `./hello`.",
        commands=["gcc -o hello hello.c", "./hello"],
        book_ref="Ch 1: Try It Out — Your First Linux C Program (p. 7)",
        hint="Use the Code Editor to write `hello.c`, then `gcc -o hello hello.c`.",
        setup_fn=_setup_24,
        verify_fn=_verify_24,
        starter_files=["TASK.txt"],
    ),
    LevelSpec(
        id=25, stage=STAGE, stage_title=STAGE_TITLE,
        title="Fixing Missing Standard Headers", mode="build",
        goal="`broken.c` uses `printf`, `exit`, and `EXIT_SUCCESS` without headers. Fix `broken.c` so it compiles cleanly with `-Wall -Werror`, and compile it to `./fixed`.",
        commands=["gcc -Wall -Werror -o fixed broken.c", "./fixed"],
        book_ref="Ch 1: Your First Linux C Program & Header Files (pp. 7, 9)",
        hint="Add `#include <stdio.h>` and `#include <stdlib.h>` at the top of `broken.c`.",
        setup_fn=_setup_25,
        verify_fn=_verify_25,
        starter_files=["broken.c"],
    ),
    LevelSpec(
        id=26, stage=STAGE, stage_title=STAGE_TITLE,
        title="Program Exit Status (`EXIT_SUCCESS` / `EXIT_FAILURE`)", mode="build",
        goal="Write `status_check.c` and compile to `./status_check`: exit with `EXIT_FAILURE` (1) when given no CLI arguments (`argc < 2`), and exit with `42` when given at least one argument.",
        commands=["gcc -o status_check status_check.c", "./status_check; echo $?"],
        book_ref="Ch 1: Header Files — EXIT_FAILURE / EXIT_SUCCESS (p. 9)",
        hint="Check `if (argc < 2) return EXIT_FAILURE; return 42;` in `main(int argc, char *argv[])`.",
        setup_fn=_setup_26,
        verify_fn=_verify_26,
        starter_files=["TASK.txt"],
    ),
    LevelSpec(
        id=27, stage=STAGE, stage_title=STAGE_TITLE,
        title="Stage 1 of GCC: Preprocessing (`-E`)", mode="investigate",
        goal="Run only the C preprocessor on `secret_macro.c` (`gcc -E`) to see how `COMBINE(PART_ONE, PART_TWO)` expands, then combine the two adjacent string literals to form the flag.",
        commands=["gcc -E secret_macro.c"],
        book_ref="Ch 1: Getting Help — man gcc (-E) (p. 15)",
        hint="Run `gcc -E secret_macro.c` and join the two quoted parts (remove spaces/quotes between them).",
        setup_fn=_setup_27,
    ),
    LevelSpec(
        id=28, stage=STAGE, stage_title=STAGE_TITLE,
        title="Stage 2 of GCC: Assembly (`-S`)", mode="hybrid",
        goal="Stop GCC after compilation to assembly (`gcc -S puzzle.c`) to create `puzzle.s`. Inspect `puzzle.s` for the flag string (or click Verify).",
        commands=["gcc -S puzzle.c", "cat puzzle.s"],
        book_ref="Ch 1: Getting Help — man gcc (-S) (p. 15)",
        hint="Run `gcc -S puzzle.c`, then `grep BLP1 puzzle.s`.",
        setup_fn=_setup_28,
        verify_fn=_verify_28,
        starter_files=["puzzle.c"],
    ),
    LevelSpec(
        id=29, stage=STAGE, stage_title=STAGE_TITLE,
        title="Stage 3 of GCC: Compile Only (`-c`)", mode="build",
        goal="`module.c` has no `main()` function, so full linking fails. Compile it to a relocatable object file `module.o` using `-c`.",
        commands=["gcc -c module.c", "file module.o"],
        book_ref="Ch 1: Static Libraries — gcc -c (p. 11)",
        hint="Run `gcc -c module.c`.",
        setup_fn=_setup_29,
        verify_fn=_verify_29,
        starter_files=["module.c"],
    ),
    LevelSpec(
        id=30, stage=STAGE, stage_title=STAGE_TITLE,
        title="Stage 3 Checkpoint: Full 4-Step GCC Pipeline", mode="build",
        goal="Manually produce `pipeline.i` (`-E`), `pipeline.s` (`-S`), `pipeline.o` (`-c`), and final executable `pipeline` from `pipeline.c`.",
        commands=["gcc -E", "gcc -S", "gcc -c", "gcc -o pipeline"],
        book_ref="Ch 1: The C Compiler & man gcc (pp. 7, 15)",
        hint="Follow the 4 commands in `TASK.txt`.",
        setup_fn=_setup_30,
        verify_fn=_verify_30,
        starter_files=["TASK.txt", "pipeline.c"],
    ),
]
