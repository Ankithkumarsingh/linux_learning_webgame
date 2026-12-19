"""Stage 4 (Levels 31-40): Development System Roadmap & Multi-File Builds."""

from __future__ import annotations

from pathlib import Path

from game.helpers import LevelSpec, VerifyResult, build_object, compile_c, nm_symbols, run_tool, verify_binary_output, write_files

STAGE = 4
STAGE_TITLE = "Dev System Roadmap & Multi-File Builds"


def _setup_31(w: Path, flag: str) -> None:
    write_files(
        w,
        {
            "roadmap/usr/bin/sys_app": "#!/bin/sh\necho 'System vendor app'\n",
            "roadmap/usr/local/bin/local_tool": f"#!/bin/sh\necho 'Local admin hierarchy tool: {flag}'\n",
            "roadmap/opt/pkg/app": "#!/bin/sh\necho 'Opt package'\n",
        },
        executable={"roadmap/usr/bin/sys_app", "roadmap/usr/local/bin/local_tool", "roadmap/opt/pkg/app"},
    )


def _setup_32(w: Path, flag: str) -> None:
    write_files(
        w,
        {
            "README": (
                "GCC stores internal compiler passes (cc1, collect2) and compiler headers under /usr/lib/gcc/...\n"
                "Run `gcc -print-search-dirs` to see where GCC searches for programs and libraries!\n"
            ),
            "check_gcc.sh": (
                "#!/bin/sh\n"
                "if gcc -print-search-dirs | grep -q '/usr/lib/gcc'; then\n"
                f"  echo 'GCC internal search dirs confirmed: {flag}'\n"
                "else\n"
                "  gcc -print-search-dirs | head -n 3\n"
                f"  echo '{flag}'\n"
                "fi\n"
            ),
        },
        executable={"check_gcc.sh"},
    )


def _setup_33(w: Path, flag: str) -> None:
    write_files(
        w,
        {
            "x11_notes/history.txt": (
                "In the book (p. 8): X Window System (X11R7) tools traditionally lived in /usr/X11 or /usr/bin/X11\n"
                "(and /usr/openwin on Sun Solaris).\n"
                f"x11_roadmap_token={flag}\n"
            )
        },
    )


def _setup_34(w: Path, flag: str) -> None:
    write_files(
        w,
        {
            "mytool.c": (
                "#include <stdio.h>\n"
                "int main(void) {\n"
                '    puts("HOME_BIN_READY");\n'
                "    return 0;\n"
                "}\n"
            ),
            "TASK.txt": "Create directory `home_bin`, compile `mytool.c` to `home_bin/mytool`, and verify.\n",
        },
    )


def _verify_34(w: Path, flag: str) -> VerifyResult:
    return verify_binary_output(w, "home_bin/mytool", expected_exact="HOME_BIN_READY")


def _setup_35(w: Path, flag: str) -> None:
    write_files(
        w,
        {
            "inspect_cc.sh": (
                "#!/bin/sh\n"
                "ls -l /usr/bin/cc /usr/bin/gcc 2>/dev/null\n"
                f"echo 'Symlink verified: {flag}'\n"
            )
        },
        executable={"inspect_cc.sh"},
    )


def _setup_36(w: Path, flag: str) -> None:
    write_files(
        w,
        {
            "_src.c": (
                "int hidden_key_42(void) { return 42; }\n"
                f'const char *blp_secret_sym(void) {{ return "{flag}"; }}\n'
            ),
            "caller_template.c": (
                "#include <stdio.h>\n"
                "const char *blp_secret_sym(void);\n"
                "int main(void) {\n"
                "    /* Inspect mystery.o with `nm mystery.o`, then link with caller.c! */\n"
                '    printf("%s\\n", blp_secret_sym());\n'
                "    return 0;\n"
                "}\n"
            ),
        },
    )
    build_object(w, "_src.c")
    (w / "_src.o").rename(w / "mystery.o")
    (w / "_src.c").unlink()


def _verify_36(w: Path, flag: str) -> VerifyResult:
    return verify_binary_output(w, "reveal", expected_substring=flag)


def _setup_37(w: Path, flag: str) -> None:
    write_files(
        w,
        {
            "main.c": (
                "#include <stdio.h>\n"
                "int compute_magic(int x);\n"
                "int main(void) {\n"
                '    printf("magic=%d\\n", compute_magic(21));\n'
                "    return 0;\n"
                "}\n"
            ),
            "helper.c": "int compute_magic(int x) { return x * 2; }\n",
        },
    )


def _verify_37(w: Path, flag: str) -> VerifyResult:
    return verify_binary_output(w, "app", expected_exact="magic=42")


def _setup_38(w: Path, flag: str) -> None:
    write_files(
        w,
        {
            "part_a.c": "int part_a(void) { return 10; }\n",
            "part_b.c": "int part_b(void) { return 32; }\n",
            "driver.c": (
                "#include <stdio.h>\n"
                "int part_a(void);\n"
                "int part_b(void);\n"
                "int main(void) {\n"
                '    printf("sum=%d\\n", part_a() + part_b());\n'
                "    return 0;\n"
                "}\n"
            ),
        },
    )
    build_object(w, "part_a.c")
    build_object(w, "part_b.c")
    (w / "part_a.c").unlink()
    (w / "part_b.c").unlink()


def _verify_38(w: Path, flag: str) -> VerifyResult:
    return verify_binary_output(w, "driver", expected_exact="sum=42")


def _setup_39(w: Path, flag: str) -> None:
    write_files(
        w,
        {
            "mod_one.c": (
                "#include <stdio.h>\n"
                "int main(void) {\n"
                '    puts("ONE");\n'
                "    return 0;\n"
                "}\n"
            ),
            "mod_two.c": (
                "#include <stdio.h>\n"
                "int main(void) {\n"
                '    puts("TWO");\n'
                "    return 0;\n"
                "}\n"
            ),
            "TASK.txt": (
                "Compiling mod_one.c and mod_two.c together fails with `multiple definition of main`.\n"
                "Refactor mod_two.c to expose `void print_two(void)` instead of `main`, call it from mod_one.c,\n"
                "and compile both into `./combined` printing:\nONE\nTWO\n"
            ),
        },
    )


def _verify_39(w: Path, flag: str) -> VerifyResult:
    return verify_binary_output(w, "combined", expected_exact="ONE\nTWO")


def _setup_40(w: Path, flag: str) -> None:
    write_files(
        w,
        {
            "vault_core.c": f'const char *core_banner(void) {{ return "CORE_OK"; }}\n',
            "mod1.c": "int step1(void) { return 100; }\n",
            "mod2.c": "int step2(void) { return 23; }\n",
            "app_main.c": (
                "#include <stdio.h>\n"
                "const char *core_banner(void);\n"
                "int step1(void);\n"
                "int step2(void);\n"
                "int main(void) {\n"
                '    printf("%s:%d\\n", core_banner(), step1() + step2());\n'
                "    return 0;\n"
                "}\n"
            ),
        },
    )
    build_object(w, "vault_core.c")
    (w / "vault_core.c").unlink()


def _verify_40(w: Path, flag: str) -> VerifyResult:
    for obj in ("mod1.o", "mod2.o"):
        if not (w / obj).exists():
            return VerifyResult(False, f"Compile {obj[:-2]}.c with `gcc -c` first so {obj} exists.")
    return verify_binary_output(w, "final_app", expected_exact="CORE_OK:123")


LEVELS: list[LevelSpec] = [
    LevelSpec(
        id=31, stage=STAGE, stage_title=STAGE_TITLE,
        title="System vs Local Binary Hierarchies", mode="investigate",
        goal="In the simulated `roadmap/` tree, vendor apps live in `usr/bin`, optional packages in `opt`, and locally compiled tools in `usr/local/bin`. Run the local tool!",
        commands=["ls", "find roadmap", "./roadmap/usr/local/bin/local_tool"],
        book_ref="Ch 1: Development System Roadmap — Applications (p. 8)",
        hint="Run `./roadmap/usr/local/bin/local_tool`.",
        setup_fn=_setup_31,
    ),
    LevelSpec(
        id=32, stage=STAGE, stage_title=STAGE_TITLE,
        title="GCC Internal Compiler Directories", mode="investigate",
        goal="Inspect GCC's internal search directories (`gcc -print-search-dirs`), then run `./check_gcc.sh`.",
        commands=["gcc -print-search-dirs", "./check_gcc.sh"],
        book_ref="Ch 1: Development System Roadmap — GCC Passes (p. 9)",
        hint="Run `gcc -print-search-dirs` and `./check_gcc.sh`.",
        setup_fn=_setup_32,
    ),
    LevelSpec(
        id=33, stage=STAGE, stage_title=STAGE_TITLE,
        title="X Window System Paths", mode="investigate",
        goal="Read `x11_notes/history.txt` to see the traditional X11 installation directories discussed in Chapter 1 and obtain the token.",
        commands=["cat", "ls"],
        book_ref="Ch 1: Applications — X Window System (p. 8)",
        hint="Run `cat x11_notes/history.txt`.",
        setup_fn=_setup_33,
    ),
    LevelSpec(
        id=34, stage=STAGE, stage_title=STAGE_TITLE,
        title="Personal `~/bin` Development Directory", mode="build",
        goal="Create `home_bin/` (following the book's recommendation to keep personal dev binaries in a home folder) and compile `mytool.c` to `home_bin/mytool`.",
        commands=["mkdir home_bin", "gcc -o home_bin/mytool mytool.c"],
        book_ref="Ch 1: Applications — Personal Folders (p. 8)",
        hint="Run `mkdir -p home_bin && gcc -o home_bin/mytool mytool.c`.",
        setup_fn=_setup_34,
        verify_fn=_verify_34,
        starter_files=["TASK.txt", "mytool.c"],
    ),
    LevelSpec(
        id=35, stage=STAGE, stage_title=STAGE_TITLE,
        title="Tracing `cc` and `gcc` Symlinks", mode="investigate",
        goal="Check how `/usr/bin/cc` relates to `gcc` on Linux by running `ls -l /usr/bin/cc` and `./inspect_cc.sh`.",
        commands=["ls -l /usr/bin/cc", "./inspect_cc.sh"],
        book_ref="Ch 1: The C Compiler (p. 7)",
        hint="Run `./inspect_cc.sh`.",
        setup_fn=_setup_35,
    ),
    LevelSpec(
        id=36, stage=STAGE, stage_title=STAGE_TITLE,
        title="Linking a Precompiled `.o` Object Module", mode="hybrid",
        goal="Inspect `mystery.o` with `nm`, then link `caller_template.c` and `mystery.o` into `./reveal` and run it!",
        commands=["nm mystery.o", "gcc -o reveal caller_template.c mystery.o", "./reveal"],
        book_ref="Ch 1: Static Libraries — Object Modules (pp. 11–12)",
        hint="Run `gcc -o reveal caller_template.c mystery.o && ./reveal`.",
        setup_fn=_setup_36,
        verify_fn=_verify_36,
        starter_files=["caller_template.c"],
    ),
    LevelSpec(
        id=37, stage=STAGE, stage_title=STAGE_TITLE,
        title="Multi-File Compilation", mode="build",
        goal="Compiling `main.c` alone fails with `undefined reference to compute_magic`. Compile both `main.c` and `helper.c` together into `./app`.",
        commands=["gcc -o app main.c helper.c", "./app"],
        book_ref="Ch 1: Programming Linux & Libraries (pp. 11–12)",
        hint="Run `gcc -o app main.c helper.c`.",
        setup_fn=_setup_37,
        verify_fn=_verify_37,
        starter_files=["main.c", "helper.c"],
    ),
    LevelSpec(
        id=38, stage=STAGE, stage_title=STAGE_TITLE,
        title="Combining Separate `.o` Files", mode="build",
        goal="Compile `driver.c` and link it with precompiled `part_a.o` and `part_b.o` into `./driver`.",
        commands=["gcc -c driver.c", "gcc -o driver driver.o part_a.o part_b.o"],
        book_ref="Ch 1: Static Libraries — Step 5 (p. 12)",
        hint="Run `gcc -o driver driver.c part_a.o part_b.o`.",
        setup_fn=_setup_38,
        verify_fn=_verify_38,
        starter_files=["driver.c"],
    ),
    LevelSpec(
        id=39, stage=STAGE, stage_title=STAGE_TITLE,
        title="Resolving Duplicate `main` Symbols", mode="build",
        goal="Both `mod_one.c` and `mod_two.c` define `main()`. Refactor `mod_two.c` to provide `print_two()`, call it from `mod_one.c`, and compile to `./combined`.",
        commands=["gcc -o combined mod_one.c mod_two.c", "./combined"],
        book_ref="Ch 1: Static Libraries — Step 2 (p. 11)",
        hint="In `mod_two.c` rename `main` to `void print_two(void)`; declare and call `print_two()` in `mod_one.c`.",
        setup_fn=_setup_39,
        verify_fn=_verify_39,
        starter_files=["TASK.txt", "mod_one.c", "mod_two.c"],
    ),
    LevelSpec(
        id=40, stage=STAGE, stage_title=STAGE_TITLE,
        title="Stage 4 Checkpoint: Multi-Module Assembly", mode="build",
        goal="Compile `mod1.c` and `mod2.c` separately to `mod1.o` and `mod2.o`, then link `app_main.c`, `mod1.o`, `mod2.o`, and `vault_core.o` into `./final_app`.",
        commands=["gcc -c mod1.c mod2.c", "gcc -o final_app app_main.c mod1.o mod2.o vault_core.o"],
        book_ref="Ch 1: Development System Roadmap (pp. 8–12)",
        hint="Run `gcc -c mod1.c mod2.c && gcc -o final_app app_main.c mod1.o mod2.o vault_core.o`.",
        setup_fn=_setup_40,
        verify_fn=_verify_40,
        starter_files=["app_main.c", "mod1.c", "mod2.c"],
    ),
]
