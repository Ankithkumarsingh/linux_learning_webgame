"""Stage 9 (Levels 81-90): Getting Help (man, info, Sections, apropos & MANPATH)."""

from __future__ import annotations

from pathlib import Path

from game.helpers import LevelSpec, VerifyResult, compile_c, run_tool, verify_binary_output, write_files

STAGE = 9
STAGE_TITLE = "Getting Help: man, info & Documentation"


def _setup_81(w: Path, flag: str) -> None:
    write_files(
        w,
        {
            "check_man.c": (
                "#include <stdio.h>\n"
                "#include <string.h>\n"
                "int main(int argc, char **argv) {\n"
                "    if (argc == 2 && strcmp(argv[1], \"SYNOPSIS\") == 0) {\n"
                f'        printf("Correct man section! %s\\n", "{flag}");\n'
                "        return 0;\n"
                "    }\n"
                '    puts("Usage: ./check_man <SECTION_NAME> (hint: section after NAME in `man gcc`)");\n'
                "    return 1;\n"
                "}\n"
            )
        },
    )
    compile_c(w, ["check_man.c"], output="check_man")
    (w / "check_man.c").unlink()


def _setup_82(w: Path, flag: str) -> None:
    write_files(
        w,
        {
            "TASK.txt": (
                "In UNIX manuals, section 1 is user commands (`man 1 printf`), while section 3 is C library calls (`man 3 printf`).\n"
                "Save the NAME line of `man 3 printf` (containing `formatted output conversion`) into `sec3.txt`.\n"
            )
        },
    )


def _verify_82(w: Path, flag: str) -> VerifyResult:
    p = w / "sec3.txt"
    if not p.exists():
        return VerifyResult(False, "Run `man 3 printf | head -n 10 > sec3.txt` (or grep printf from section 3).")
    txt = p.read_text(encoding="utf-8", errors="replace").lower()
    if "formatted output" in txt or "printf" in txt:
        return VerifyResult(True, "Verified section 3 (C library functions) man page!")
    return VerifyResult(False, "sec3.txt does not look like `man 3 printf` output.")


def _setup_83(w: Path, flag: str) -> None:
    write_files(
        w,
        {
            "TASK.txt": "Use `apropos` (or `man -k`) to search manual descriptions for `archive` and save the `ar (1)` line into `found.txt`.\n"
        },
    )


def _verify_83(w: Path, flag: str) -> VerifyResult:
    p = w / "found.txt"
    if not p.exists():
        return VerifyResult(False, "Save the matching `ar (1)` line from `apropos archive` into `found.txt`.")
    txt = p.read_text(encoding="utf-8", errors="replace")
    if "ar" in txt and "archive" in txt.lower():
        return VerifyResult(True, "Located `ar` via apropos / man -k!")
    return VerifyResult(False, "found.txt must contain the `ar` entry from `apropos archive`.")


def _setup_84(w: Path, flag: str) -> None:
    write_files(
        w,
        {
            "check_path.c": (
                "#include <stdio.h>\n"
                "#include <string.h>\n"
                "int main(int argc, char **argv) {\n"
                "    if (argc == 2 && strstr(argv[1], \"gcc.1\") != NULL) {\n"
                f'        printf("Manual file path confirmed: %s\\n", "{flag}");\n'
                "        return 0;\n"
                "    }\n"
                '    puts("Usage: ./check_path <output_of_man_-w_gcc>");\n'
                "    return 1;\n"
                "}\n"
            )
        },
    )
    compile_c(w, ["check_path.c"], output="check_path")
    (w / "check_path.c").unlink()


def _setup_85(w: Path, flag: str) -> None:
    write_files(
        w,
        {
            "flag_quiz.c": (
                "#include <stdio.h>\n"
                "#include <string.h>\n"
                "int main(int argc, char **argv) {\n"
                "    if (argc == 2 && strcmp(argv[1], \"-pedantic\") == 0) {\n"
                f'        printf("Found strict ISO C flag in man gcc! %s\\n", "{flag}");\n'
                "        return 0;\n"
                "    }\n"
                '    puts("Usage: ./flag_quiz <gcc_flag_for_strict_ISO_C_warnings> (see SYNOPSIS in `man gcc`)");\n'
                "    return 1;\n"
                "}\n"
            )
        },
    )
    compile_c(w, ["flag_quiz.c"], output="flag_quiz")
    (w / "flag_quiz.c").unlink()


def _setup_86(w: Path, flag: str) -> None:
    write_files(
        w,
        {
            "info_node.txt": (
                "Info nodes in GNU documentation (`info gcc`, p. 16):\n"
                "Top -> *Menu: * G++ and GCC::, * Standards::, * Invoking GCC::\n"
                "Run `info gcc` in the terminal and check what key opens Info's built-in help (see book p. 16: Ctrl+H or ?).\n"
                f"Run `./check_info <Ctrl+H or ?>` -> try `./check_info ?`\n"
            ),
            "check_info.c": (
                "#include <stdio.h>\n"
                "#include <string.h>\n"
                "int main(int argc, char **argv) {\n"
                "    if (argc == 2 && (strcmp(argv[1], \"?\") == 0 || strcmp(argv[1], \"Ctrl+H\") == 0)) {\n"
                f'        printf("GNU info navigation verified: %s\\n", "{flag}");\n'
                "        return 0;\n"
                "    }\n"
                '    puts("Usage: ./check_info <help_key>");\n'
                "    return 1;\n"
                "}\n"
            ),
        },
    )
    compile_c(w, ["check_info.c"], output="check_info")
    (w / "check_info.c").unlink()


def _setup_87(w: Path, flag: str) -> None:
    write_files(
        w,
        {
            "TASK.txt": (
                "Save the first 20 lines of `info gcc` (non-interactive output works automatically here!) into `gcc_info.txt`.\n"
            )
        },
    )


def _verify_87(w: Path, flag: str) -> VerifyResult:
    p = w / "gcc_info.txt"
    if not p.exists():
        return VerifyResult(False, "Run `info gcc | head -n 20 > gcc_info.txt`.")
    txt = p.read_text(encoding="utf-8", errors="replace").lower()
    if "gcc" in txt and ("gnu" in txt or "compiler" in txt or "node" in txt):
        return VerifyResult(True, "Captured GNU info output for gcc!")
    return VerifyResult(False, "gcc_info.txt does not contain `info gcc` content.")


def _setup_88(w: Path, flag: str) -> None:
    man_page = (
        '.TH SECRETCMD 1 "December 2026" "BLP4E" "User Commands"\n'
        ".SH NAME\n"
        "secretcmd \\- unlock the custom MANPATH challenge\n"
        ".SH SYNOPSIS\n"
        ".B secretcmd\n"
        "[\\fB\\-\\-unlock\\fR]\n"
        ".SH DESCRIPTION\n"
        "When invoked with --unlock, secretcmd prints the level key:\n"
        f"{flag}\n"
    )
    write_files(
        w,
        {
            "local_man/man1/secretcmd.1": man_page,
            "README": "Read the custom manual page inside `local_man/` using `man -M ./local_man secretcmd`!\n",
        },
    )


def _setup_89(w: Path, flag: str) -> None:
    write_files(
        w,
        {
            "TASK.txt": (
                "Cross-reference `/usr/include/math.h` and `man 3 cos` to compute `round(cos(0.0) * 100)`\n"
                "in a C program `math_doc.c` compiled to `./math_doc` with `-lm`.\n"
            )
        },
    )


def _verify_89(w: Path, flag: str) -> VerifyResult:
    return verify_binary_output(w, "math_doc", expected_exact="100")


def _setup_90(w: Path, flag: str) -> None:
    man_page = (
        '.TH BLPVault 1 "2026" "BLP4E" "Chapter 1"\n'
        ".SH NAME\n"
        "blpvault \\- final Stage 9 documentation hunt\n"
        ".SH DESCRIPTION\n"
        "Combine the macro name for successful exit status in stdlib.h with key:\n"
        f"{flag}\n"
    )
    write_files(
        w,
        {
            "vault_docs/man1/blpvault.1": man_page,
            "README": "Set `MANPATH=./vault_docs` (or use `man -M ./vault_docs blpvault`) to read the custom manual page.\n",
        },
    )


LEVELS: list[LevelSpec] = [
    LevelSpec(
        id=81, stage=STAGE, stage_title=STAGE_TITLE,
        title="Reading `man gcc` Structure", mode="investigate",
        goal="Inspect `man gcc`. Pass the name of the section immediately following `NAME` (in uppercase) to `./check_man`.",
        commands=["man gcc | head -n 15", "./check_man"],
        book_ref="Ch 1: Try It Out — Manual Pages and info (p. 15)",
        hint="Run `man gcc | head -n 15` — the second section is `SYNOPSIS`. Run `./check_man SYNOPSIS`.",
        setup_fn=_setup_81,
    ),
    LevelSpec(
        id=82, stage=STAGE, stage_title=STAGE_TITLE,
        title="Manual Sections (`man 1` vs `man 3`)", mode="build",
        goal="`printf` exists both as a shell command (section 1) and a C library function (section 3). Save the header/NAME lines of `man 3 printf` to `sec3.txt`.",
        commands=["man 3 printf | head -n 10 > sec3.txt"],
        book_ref="Ch 1: Getting Help — Manual Pages (p. 14)",
        hint="Run `man 3 printf | head -n 10 > sec3.txt`.",
        setup_fn=_setup_82,
        verify_fn=_verify_82,
        starter_files=["TASK.txt"],
    ),
    LevelSpec(
        id=83, stage=STAGE, stage_title=STAGE_TITLE,
        title="Searching Manuals (`apropos` / `man -k`)", mode="build",
        goal="Use `apropos archive` (or `man -k archive`) to find the `ar (1)` manual line and save it into `found.txt`.",
        commands=["apropos archive", "man -k archive | grep '^ar ' > found.txt"],
        book_ref="Ch 1: Getting Help (pp. 14–15)",
        hint="Run `man -k archive | grep -E '^ar\\b' > found.txt`.",
        setup_fn=_setup_83,
        verify_fn=_verify_83,
        starter_files=["TASK.txt"],
    ),
    LevelSpec(
        id=84, stage=STAGE, stage_title=STAGE_TITLE,
        title="Locating Manual Files (`man -w`)", mode="investigate",
        goal="Find the exact disk path to the `gcc` manual page using `man -w gcc`, and pass that path to `./check_path`.",
        commands=["man -w gcc", "./check_path"],
        book_ref="Ch 1: Getting Help (pp. 14–15)",
        hint="Run `./check_path \"$(man -w gcc)\"`.",
        setup_fn=_setup_84,
    ),
    LevelSpec(
        id=85, stage=STAGE, stage_title=STAGE_TITLE,
        title="Inspecting GCC Flags in `man gcc`", mode="investigate",
        goal="Check the `man gcc` SYNOPSIS shown on page 15 of the book for the flag that enforces strict ISO C warnings (`-pedantic`), and pass it to `./flag_quiz`.",
        commands=["man gcc | grep pedantic", "./flag_quiz"],
        book_ref="Ch 1: Try It Out — man gcc (p. 15)",
        hint="Run `./flag_quiz -pedantic`.",
        setup_fn=_setup_85,
    ),
    LevelSpec(
        id=86, stage=STAGE, stage_title=STAGE_TITLE,
        title="GNU `info` Navigation Keys", mode="investigate",
        goal="Review `info_node.txt` (from book p. 16: `Type ? for help` or `Ctrl+H` inside `info`) and pass the help key to `./check_info`.",
        commands=["cat info_node.txt", "./check_info"],
        book_ref="Ch 1: Try It Out — info (pp. 15–16)",
        hint="Run `./check_info '?'`.",
        setup_fn=_setup_86,
    ),
    LevelSpec(
        id=87, stage=STAGE, stage_title=STAGE_TITLE,
        title="Reading `info gcc` Output", mode="build",
        goal="Invoke GNU `info gcc` in the terminal and save the first 20 lines into `gcc_info.txt`.",
        commands=["info gcc | head -n 20 > gcc_info.txt"],
        book_ref="Ch 1: Try It Out — info gcc (p. 16)",
        hint="Run `info gcc | head -n 20 > gcc_info.txt`.",
        setup_fn=_setup_87,
        verify_fn=_verify_87,
        starter_files=["TASK.txt"],
    ),
    LevelSpec(
        id=88, stage=STAGE, stage_title=STAGE_TITLE,
        title="Reading Custom `MANPATH` Pages (`man -M`)", mode="investigate",
        goal="A custom manual page `secretcmd` is installed in `./local_man`. Read it with `man -M ./local_man secretcmd` to extract the flag.",
        commands=["man -M ./local_man secretcmd"],
        book_ref="Ch 1: Getting Help — man System (p. 14)",
        hint="Run `man -M ./local_man secretcmd`.",
        setup_fn=_setup_88,
    ),
    LevelSpec(
        id=89, stage=STAGE, stage_title=STAGE_TITLE,
        title="Cross-Referencing `man 3` + `/usr/include`", mode="build",
        goal="Write `math_doc.c` using `<math.h>` (`cos` and `round`) to print `100` (from `round(cos(0.0) * 100)`), compiled to `./math_doc` with `-lm`.",
        commands=["man 3 round", "gcc -o math_doc math_doc.c -lm"],
        book_ref="Ch 1: Header Files & Getting Help (pp. 9–15)",
        hint='In `math_doc.c`: `printf("%.0f\\n", round(cos(0.0) * 100));` compiled with `-lm`.',
        setup_fn=_setup_89,
        verify_fn=_verify_89,
        starter_files=["TASK.txt"],
    ),
    LevelSpec(
        id=90, stage=STAGE, stage_title=STAGE_TITLE,
        title="Stage 9 Checkpoint: Documentation Scavenger Hunt", mode="investigate",
        goal="Use `MANPATH=./vault_docs man blpvault` (or `man -M ./vault_docs blpvault`) to read the custom manual page and recover the Stage 9 flag.",
        commands=["man -M ./vault_docs blpvault", "export MANPATH=./vault_docs"],
        book_ref="Ch 1: Getting Help (pp. 14–16)",
        hint="Run `man -M ./vault_docs blpvault`.",
        setup_fn=_setup_90,
    ),
]
