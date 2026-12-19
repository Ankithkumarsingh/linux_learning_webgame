"""Stage 5 (Levels 41-50): Header Files, /usr/include, -I & Include Guards."""

from __future__ import annotations

from pathlib import Path

from game.helpers import LevelSpec, VerifyResult, compile_c, verify_binary_output, write_files

STAGE = 5
STAGE_TITLE = "Header Files & Include Paths (-I)"


def _setup_41(w: Path, flag: str) -> None:
    write_files(
        w,
        {
            "TASK.txt": (
                "Look up the numeric values of EXIT_SUCCESS and EXIT_FAILURE in /usr/include/stdlib.h\n"
                "using grep, then run `./check_exit <EXIT_SUCCESS> <EXIT_FAILURE>`.\n"
            ),
            "check_exit.c": (
                "#include <stdio.h>\n"
                "#include <string.h>\n"
                "int main(int argc, char **argv) {\n"
                "    if (argc == 3 && strcmp(argv[1], \"0\") == 0 && strcmp(argv[2], \"1\") == 0) {\n"
                f'        printf("Verified /usr/include/stdlib.h: %s\\n", "{flag}");\n'
                "        return 0;\n"
                "    }\n"
                '    puts("Usage: ./check_exit <EXIT_SUCCESS> <EXIT_FAILURE>");\n'
                "    return 1;\n"
                "}\n"
            ),
        },
    )
    compile_c(w, ["check_exit.c"], output="check_exit")
    (w / "check_exit.c").unlink()


def _setup_42(w: Path, flag: str) -> None:
    write_files(
        w,
        {
            "TASK.txt": (
                "Follow the book example (p. 9): run `grep EXIT_ /usr/include/*.h`\n"
                "and save the line defining EXIT_SUCCESS into `exit_line.txt`.\n"
            )
        },
    )


def _verify_42(w: Path, flag: str) -> VerifyResult:
    p = w / "exit_line.txt"
    if not p.exists():
        return VerifyResult(False, "Create exit_line.txt containing the #define EXIT_SUCCESS line from /usr/include/stdlib.h.")
    txt = p.read_text(encoding="utf-8", errors="replace")
    if "EXIT_SUCCESS" in txt and "0" in txt:
        return VerifyResult(True, "Found EXIT_SUCCESS in /usr/include/stdlib.h!")
    return VerifyResult(False, "exit_line.txt does not contain the #define EXIT_SUCCESS 0 line.")


def _setup_43(w: Path, flag: str) -> None:
    write_files(
        w,
        {
            "sys_hdr_check.c": (
                "#include <stdio.h>\n"
                "#include <sys/types.h>\n"
                "#include <linux/limits.h>\n"
                "int main(void) {\n"
                f'    printf("PATH_MAX=%d flag=%s\\n", PATH_MAX, "{flag}");\n'
                "    return 0;\n"
                "}\n"
            )
        },
    )


def _setup_44(w: Path, flag: str) -> None:
    write_files(
        w,
        {
            "local_cfg.h": '#define LOCAL_PORT 8080\n',
            "broken_inc.c": (
                "/* Fix include style: standard headers use <...>, local headers use \"...\" */\n"
                '#include "stdio.h"\n'
                "#include <local_cfg.h>\n"
                "int main(void) {\n"
                '    printf("PORT=%d\\n", LOCAL_PORT);\n'
                "    return 0;\n"
                "}\n"
            ),
        },
    )


def _verify_44(w: Path, flag: str) -> VerifyResult:
    txt = (w / "broken_inc.c").read_text(encoding="utf-8")
    if "<stdio.h>" not in txt or '"local_cfg.h"' not in txt:
        return VerifyResult(False, 'Use #include <stdio.h> for standard headers and #include "local_cfg.h" for local headers.')
    return verify_binary_output(w, "fixed_inc", expected_exact="PORT=8080")


def _setup_45(w: Path, flag: str) -> None:
    write_files(
        w,
        {
            "bill.c": '#include <stdio.h>\n#include "lib.h"\nvoid bill(char *arg) { printf("bill: we passed %s\\n", arg); }\n',
            "fred.c": '#include <stdio.h>\n#include "lib.h"\nvoid fred(int arg) { printf("fred: we passed %d\\n", arg); }\n',
            "program.c": (
                "#include <stdlib.h>\n"
                '#include "lib.h"\n'
                "int main(void) {\n"
                '    bill("Hello World");\n'
                "    exit(0);\n"
                "}\n"
            ),
            "TASK.txt": "Create `lib.h` declaring `void bill(char *);` and `void fred(int);`, then compile all into `./program`.\n",
        },
    )


def _verify_45(w: Path, flag: str) -> VerifyResult:
    if not (w / "lib.h").exists():
        return VerifyResult(False, "Create lib.h declaring bill and fred.")
    return verify_binary_output(w, "program", expected_exact="bill: we passed Hello World")


def _setup_46(w: Path, flag: str) -> None:
    write_files(
        w,
        {
            "vendor/include/secret_api.h": f'#define VENDOR_KEY "{flag}"\n',
            "use_vendor.c": (
                "#include <stdio.h>\n"
                '#include "secret_api.h"\n'
                "int main(void) {\n"
                '    printf("%s\\n", VENDOR_KEY);\n'
                "    return 0;\n"
                "}\n"
            ),
        },
    )


def _verify_46(w: Path, flag: str) -> VerifyResult:
    return verify_binary_output(w, "use_vendor", expected_exact=flag)


def _setup_47(w: Path, flag: str) -> None:
    write_files(
        w,
        {
            "inc_old/config.h": '#define TOKEN "OLD_WRONG_TOKEN"\n',
            "inc_new/config.h": f'#define TOKEN "{flag}"\n',
            "main.c": (
                "#include <stdio.h>\n"
                '#include "config.h"\n'
                "int main(void) {\n"
                '    puts(TOKEN);\n'
                "    return 0;\n"
                "}\n"
            ),
        },
    )


def _verify_47(w: Path, flag: str) -> VerifyResult:
    return verify_binary_output(w, "app_order", expected_exact=flag)


def _setup_48(w: Path, flag: str) -> None:
    write_files(
        w,
        {
            "types.h": "struct Point { int x; int y; };\n",
            "a.h": '#include "types.h"\n',
            "b.h": '#include "types.h"\n',
            "main.c": (
                "#include <stdio.h>\n"
                '#include "a.h"\n'
                '#include "b.h"\n'
                "int main(void) {\n"
                "    struct Point p = {3, 4};\n"
                '    printf("%d,%d\\n", p.x, p.y);\n'
                "    return 0;\n"
                "}\n"
            ),
        },
    )


def _verify_48(w: Path, flag: str) -> VerifyResult:
    hdr = (w / "types.h").read_text(encoding="utf-8")
    if "#ifndef" not in hdr or "#define" not in hdr or "#endif" not in hdr:
        return VerifyResult(False, "Add #ifndef / #define / #endif include guards to types.h.")
    return verify_binary_output(w, "guarded", expected_exact="3,4")


def _setup_49(w: Path, flag: str) -> None:
    write_files(
        w,
        {
            "lib.h": "void fred(int arg);\n",
            "fred.c": (
                "#include <stdio.h>\n"
                "/* Bug: fred.c does NOT include lib.h, and its signature mismatches! */\n"
                "void fred(char *arg) {\n"
                '    printf("fred: %s\\n", arg);\n'
                "}\n"
            ),
            "main.c": (
                "#include <stdlib.h>\n"
                '#include "lib.h"\n'
                "int main(void) {\n"
                "    fred(2026);\n"
                "    return 0;\n"
                "}\n"
            ),
        },
    )


def _verify_49(w: Path, flag: str) -> VerifyResult:
    fred_txt = (w / "fred.c").read_text(encoding="utf-8")
    if '"lib.h"' not in fred_txt:
        return VerifyResult(False, 'Include "lib.h" inside fred.c as advised in Chapter 1 (p. 11)!')
    return verify_binary_output(w, "fixed_sig", expected_exact="fred: 2026")


def _setup_50(w: Path, flag: str) -> None:
    write_files(
        w,
        {
            "include/lib.h": "void bill(char *);\nvoid fred(int);\n",
            "src/bill.c": '#include <stdio.h>\n#include "lib.h"\nvoid bill(char *arg) { printf("bill:%s\\n", arg); }\n',
            "src/fred.c": '#include <stdio.h>\n#include "lib.h"\nvoid fred(int arg) { printf("fred:%d\\n", arg); }\n',
            "src/program.c": (
                "#include <stdlib.h>\n"
                '#include "lib.h"\n'
                "int main(void) {\n"
                '    bill("BLP");\n'
                "    fred(4);\n"
                "    exit(0);\n"
                "}\n"
            ),
        },
    )


def _verify_50(w: Path, flag: str) -> VerifyResult:
    return verify_binary_output(w, "program", expected_exact="bill:BLP\nfred:4")


LEVELS: list[LevelSpec] = [
    LevelSpec(
        id=41, stage=STAGE, stage_title=STAGE_TITLE,
        title="Exploring `/usr/include`", mode="investigate",
        goal="Search `/usr/include/stdlib.h` for `EXIT_SUCCESS` and `EXIT_FAILURE`, then pass their numeric values to `./check_exit`.",
        commands=["grep EXIT_ /usr/include/stdlib.h", "./check_exit"],
        book_ref="Ch 1: Header Files (p. 9)",
        hint="Run `grep EXIT_ /usr/include/stdlib.h` then `./check_exit 0 1`.",
        setup_fn=_setup_41,
    ),
    LevelSpec(
        id=42, stage=STAGE, stage_title=STAGE_TITLE,
        title="Searching Headers with `grep`", mode="build",
        goal="Reproduce the book's header search (`grep EXIT_ /usr/include/*.h`) and save the line defining `EXIT_SUCCESS` to `exit_line.txt`.",
        commands=["grep EXIT_ /usr/include/*.h", "> exit_line.txt"],
        book_ref="Ch 1: Header Files — grep EXIT_ *.h (p. 9)",
        hint="Run `grep -h 'define.*EXIT_SUCCESS' /usr/include/stdlib.h > exit_line.txt`.",
        setup_fn=_setup_42,
        verify_fn=_verify_42,
        starter_files=["TASK.txt"],
    ),
    LevelSpec(
        id=43, stage=STAGE, stage_title=STAGE_TITLE,
        title="System & Kernel Subheaders (`sys/`, `linux/`)", mode="investigate",
        goal="Compile and run `sys_hdr_check.c`, which includes `<sys/types.h>` and `<linux/limits.h>`, to inspect `PATH_MAX` and get the flag.",
        commands=["gcc -o sys_hdr_check sys_hdr_check.c", "./sys_hdr_check"],
        book_ref="Ch 1: Header Files — /usr/include/sys & linux (p. 9)",
        hint="Run `gcc -o sys_hdr_check sys_hdr_check.c && ./sys_hdr_check`.",
        setup_fn=_setup_43,
    ),
    LevelSpec(
        id=44, stage=STAGE, stage_title=STAGE_TITLE,
        title="Angle Brackets `<...>` vs Quotes `\"...\"`", mode="build",
        goal="Fix `broken_inc.c` so system headers use `<stdio.h>` and local headers use `\"local_cfg.h\"`, then compile to `./fixed_inc`.",
        commands=["gcc -o fixed_inc broken_inc.c", "./fixed_inc"],
        book_ref="Ch 1: Header Files & Try It Out (pp. 9, 12)",
        hint="Edit `broken_inc.c` and compile with `gcc -o fixed_inc broken_inc.c`.",
        setup_fn=_setup_44,
        verify_fn=_verify_44,
        starter_files=["broken_inc.c", "local_cfg.h"],
    ),
    LevelSpec(
        id=45, stage=STAGE, stage_title=STAGE_TITLE,
        title="Creating `lib.h` (Book `bill` & `fred`)", mode="build",
        goal="Create `lib.h` declaring `void bill(char *);` and `void fred(int);`, then compile `program.c`, `bill.c`, and `fred.c` into `./program`.",
        commands=["gcc -o program program.c bill.c fred.c"],
        book_ref="Ch 1: Static Libraries — Step 3 (pp. 11–12)",
        hint="Write `lib.h` with the two prototypes and compile all `.c` files into `program`.",
        setup_fn=_setup_45,
        verify_fn=_verify_45,
        starter_files=["TASK.txt", "bill.c", "fred.c", "program.c"],
    ),
    LevelSpec(
        id=46, stage=STAGE, stage_title=STAGE_TITLE,
        title="Custom Include Directories (`-I`)", mode="hybrid",
        goal="Compile `use_vendor.c` into `./use_vendor` by telling GCC where `secret_api.h` lives using `-I`, then run it!",
        commands=["gcc -I./vendor/include -o use_vendor use_vendor.c", "./use_vendor"],
        book_ref="Ch 1: Header Files — The -I Flag (p. 9)",
        hint="Run `gcc -I./vendor/include -o use_vendor use_vendor.c`.",
        setup_fn=_setup_46,
        verify_fn=_verify_46,
        starter_files=["use_vendor.c"],
    ),
    LevelSpec(
        id=47, stage=STAGE, stage_title=STAGE_TITLE,
        title="Include Search Order with Multiple `-I`", mode="hybrid",
        goal="Both `inc_old/` and `inc_new/` contain `config.h`. Compile `main.c` into `./app_order` using `-I` order so `inc_new/config.h` wins!",
        commands=["gcc -I./inc_new -I./inc_old -o app_order main.c", "./app_order"],
        book_ref="Ch 1: Header Files — -I Search Order (p. 9)",
        hint="GCC searches `-I` directories from left to right: `-I./inc_new -I./inc_old`.",
        setup_fn=_setup_47,
        verify_fn=_verify_47,
        starter_files=["main.c"],
    ),
    LevelSpec(
        id=48, stage=STAGE, stage_title=STAGE_TITLE,
        title="Header Include Guards", mode="build",
        goal="`types.h` is included twice via `a.h` and `b.h`, causing `redefinition of struct Point`. Add `#ifndef` include guards to `types.h` and compile to `./guarded`.",
        commands=["gcc -o guarded main.c"],
        book_ref="Ch 1: Header Files (p. 9)",
        hint="Wrap `types.h` in `#ifndef TYPES_H` / `#define TYPES_H` / `#endif`.",
        setup_fn=_setup_48,
        verify_fn=_verify_48,
        starter_files=["types.h", "a.h", "b.h", "main.c"],
    ),
    LevelSpec(
        id=49, stage=STAGE, stage_title=STAGE_TITLE,
        title="Catching Header/Source Mismatches", mode="build",
        goal="As the book warns (p. 11), `fred.c` didn't `#include \"lib.h\"` and has the wrong parameter type! Include `lib.h` in `fred.c`, fix `fred(int arg)` to print `fred: <int>\\n`, and compile to `./fixed_sig`.",
        commands=["gcc -Wall -o fixed_sig main.c fred.c"],
        book_ref="Ch 1: Static Libraries — Step 3 (p. 11)",
        hint='Add `#include "lib.h"` to `fred.c`, change signature to `void fred(int arg)` and format to `%d`.',
        setup_fn=_setup_49,
        verify_fn=_verify_49,
        starter_files=["lib.h", "fred.c", "main.c"],
    ),
    LevelSpec(
        id=50, stage=STAGE, stage_title=STAGE_TITLE,
        title="Stage 5 Checkpoint: Separated `src/` & `include/`", mode="build",
        goal="Compile `src/program.c`, `src/bill.c`, and `src/fred.c` with headers in `include/` into `./program` using `-Iinclude`.",
        commands=["gcc -Iinclude -o program src/program.c src/bill.c src/fred.c"],
        book_ref="Ch 1: Header Files & Static Libraries (pp. 9–12)",
        hint="Run `gcc -Iinclude -o program src/program.c src/bill.c src/fred.c`.",
        setup_fn=_setup_50,
        verify_fn=_verify_50,
        starter_files=["include/lib.h", "src/bill.c", "src/fred.c", "src/program.c"],
    ),
]
