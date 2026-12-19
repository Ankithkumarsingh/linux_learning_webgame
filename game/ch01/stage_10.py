"""Stage 10 (Levels 91-100): Chapter 1 Mastery & Capstone Bosses."""

from __future__ import annotations

from pathlib import Path

from game.helpers import (
    LevelSpec,
    VerifyResult,
    build_object,
    build_shared_lib,
    build_static_lib,
    compile_c,
    ldd_output,
    nm_symbols,
    run_tool,
    verify_binary_output,
    write_files,
)

STAGE = 10
STAGE_TITLE = "Chapter 1 Mastery & Capstone"


def _setup_91(w: Path, flag: str) -> None:
    write_files(
        w,
        {
            "inc/engine.h": "double engine_score(double x);\n",
            "_eng.c": '#include <math.h>\ndouble engine_score(double x) { return sqrt(x) + 10.0; }\n',
            "main.c": (
                "#include <stdio.h>\n"
                '#include "engine.h"\n'
                "int main(void) {\n"
                '    printf("score=%.0f\\n", engine_score(1024.0));\n'
                "    return 0;\n"
                "}\n"
            ),
            "broken_build.sh": (
                "#!/bin/sh\n"
                "# Fix all 4 build bugs: wrong -I, wrong -L, wrong arg order, missing -lm!\n"
                "gcc -o app -L./wrong -lengine -I./wrong main.c\n"
            ),
        },
        executable={"broken_build.sh"},
    )
    build_object(w, "_eng.c")
    (w / "lib").mkdir(exist_ok=True)
    build_static_lib(w, "engine", ["_eng.o"])
    (w / "libengine.a").rename(w / "lib/libengine.a")
    (w / "_eng.c").unlink()
    (w / "_eng.o").unlink()


def _verify_91(w: Path, flag: str) -> VerifyResult:
    res = run_tool(["./broken_build.sh"], w)
    if res.returncode != 0:
        return VerifyResult(False, f"./broken_build.sh failed:\n{res.stderr}")
    return verify_binary_output(w, "app", expected_exact="score=42")


def _setup_92(w: Path, flag: str) -> None:
    write_files(
        w,
        {
            "TASK.txt": (
                "UNIX Philosophy (p. 2): Write a small C filter `upper_filter.c` -> `./upper_filter`\n"
                "that reads stdin byte-by-byte (`getchar()`), converts ASCII lowercase ('a'..'z') to uppercase (`toupper`),\n"
                "and writes to stdout (`putchar()`).\n"
            )
        },
    )


def _verify_92(w: Path, flag: str) -> VerifyResult:
    return verify_binary_output(
        w,
        "upper_filter",
        expected_exact="UNIX FILTER OK 123",
        stdin_data="unix filter ok 123\n",
    )


def _setup_93(w: Path, flag: str) -> None:
    write_files(
        w,
        {
            "keep.c": "int keep_val(void) { return 40; }\n",
            "bad.c": "int bad_val(void) { return -999; /* Fix to return 2! */ }\n",
            "app.c": (
                "#include <stdio.h>\n"
                "int keep_val(void);\n"
                "int bad_val(void);\n"
                "int main(void) { printf(\"%d\\n\", keep_val() + bad_val()); return 0; }\n"
            ),
        },
    )
    build_object(w, "keep.c")
    build_object(w, "bad.c")
    build_static_lib(w, "broken", ["keep.o", "bad.o"])
    for f in ("keep.c", "keep.o", "bad.o"):
        (w / f).unlink()


def _verify_93(w: Path, flag: str) -> VerifyResult:
    res = run_tool(["gcc", "-o", "_test_app", "app.c", "-L.", "-lbroken"], w)
    if res.returncode != 0:
        return VerifyResult(False, f"Link failed: {res.stderr}")
    check = verify_binary_output(w, "_test_app", expected_exact="42")
    (w / "_test_app").unlink(missing_ok=True)
    if not check.passed:
        return check
    return verify_binary_output(w, "app", expected_exact="42")


def _setup_94(w: Path, flag: str) -> None:
    write_files(
        w,
        {
            "dyn/_core.c": f'const char *dyn_flag(void) {{ return "{flag}"; }}\n',
            "_main.c": (
                "#include <stdio.h>\n"
                "const char *dyn_flag(void);\n"
                "int main(void) { puts(dyn_flag()); return 0; }\n"
            ),
            "README": "Diagnose `./vault` with `ldd ./vault`, fix the missing symlink in `dyn/`, and run with `LD_LIBRARY_PATH=./dyn`.\n",
        },
    )
    res = run_tool(
        ["gcc", "-fPIC", "-shared", "-Wl,-soname,libcore.so.2", "-o", "dyn/libcore.so.2.0.1", "dyn/_core.c"],
        w,
    )
    if res.returncode != 0:
        raise RuntimeError(res.stderr)
    (w / "dyn/libcore.so").symlink_to("libcore.so.2.0.1")
    compile_c(w, ["_main.c"], output="vault", flags=["-L./dyn", "-lcore"])
    (w / "dyn/_core.c").unlink()
    (w / "_main.c").unlink()


def _setup_95(w: Path, flag: str) -> None:
    write_files(
        w,
        {
            "mod1.c": "int helper_alpha(void) { return 1; }\nint unused_zeta(void) { return 2; }\n",
            "mod2.c": "int helper_beta(void) { return 3; }\n",
            "driver.c": (
                "#include <stdio.h>\n"
                "int helper_alpha(void);\n"
                "int main(void) { printf(\"%d\\n\", helper_alpha()); return 0; }\n"
            ),
            "TASK.txt": (
                "Archive mod1.o and mod2.o into libdet.a, link driver.c into ./driver using -L. -ldet,\n"
                "then run `nm ./driver > syms.txt`. Notice helper_alpha is present, while helper_beta is excluded!\n"
            ),
        },
    )


def _verify_95(w: Path, flag: str) -> VerifyResult:
    if not (w / "libdet.a").exists():
        return VerifyResult(False, "Create libdet.a from mod1.o and mod2.o.")
    res = verify_binary_output(w, "driver", expected_exact="1")
    if not res.passed:
        return res
    p = w / "syms.txt"
    if not p.exists():
        return VerifyResult(False, "Save `nm ./driver > syms.txt`.")
    txt = p.read_text(encoding="utf-8")
    if "helper_alpha" not in txt or "helper_beta" in txt:
        return VerifyResult(False, "syms.txt should contain helper_alpha (from driver) and NOT helper_beta.")
    return VerifyResult(True, "Symbol detective verified!")


def _setup_96(w: Path, flag: str) -> None:
    write_files(
        w,
        {
            "monolith.c": (
                "#include <stdio.h>\n"
                "int add_vals(int a, int b) { return a + b; }\n"
                "int mul_vals(int a, int b) { return a * b; }\n"
                "int main(void) {\n"
                '    printf("%d:%d\\n", add_vals(3, 4), mul_vals(6, 7));\n'
                "    return 0;\n"
                "}\n"
            ),
            "TASK.txt": (
                "Split monolith.c into reusable components:\n"
                "- `api.h` declaring add_vals and mul_vals\n"
                "- `api.c` implementing them -> archived into `libapi.a`\n"
                "- `client.c` containing main() -> compiled to `./client` linked with `-L. -lapi`\n"
            ),
        },
    )


def _verify_96(w: Path, flag: str) -> VerifyResult:
    for req in ("api.h", "api.c", "client.c", "libapi.a"):
        if not (w / req).exists():
            return VerifyResult(False, f"Missing required file: {req}")
    return verify_binary_output(w, "client", expected_exact="7:42")


def _setup_97(w: Path, flag: str) -> None:
    write_files(
        w,
        {
            "legacy.c": (
                "#include <stdio.h>\n"
                "/* Fix C99 // comments and implicit int / missing return so `-std=c89 -Wall -Werror -pedantic` passes! */\n"
                "main() {\n"
                "    // Old C++ style comment breaks strict -std=c89!\n"
                '    printf("ANSI_C89_OK\\n");\n'
                "}\n"
            )
        },
    )


def _verify_97(w: Path, flag: str) -> VerifyResult:
    res = compile_c(w, ["legacy.c"], output="legacy_c89_check", flags=["-std=c89", "-Wall", "-Werror", "-pedantic"])
    (w / "legacy_c89_check").unlink(missing_ok=True)
    if res.returncode != 0:
        return VerifyResult(False, f"Failed `-std=c89 -Wall -Werror -pedantic`:\n{res.stderr}")
    return verify_binary_output(w, "legacy", expected_exact="ANSI_C89_OK")


def _setup_98(w: Path, flag: str) -> None:
    write_files(
        w,
        {
            "inc/diamond.h": "int alpha_fn(int x);\ndouble beta_fn(double y);\n",
            "_a.c": "int alpha_fn(int x) { return x * 2; }\n",
            "_b.c": "#include <math.h>\ndouble beta_fn(double y) { return sqrt(y); }\n",
            "diamond.c": (
                "#include <stdio.h>\n"
                '#include "diamond.h"\n'
                "int main(void) {\n"
                '    printf("%.0f\\n", alpha_fn(17) + beta_fn(64.0));\n'
                "    return 0;\n"
                "}\n"
            ),
        },
    )
    (w / "lib").mkdir(exist_ok=True)
    build_object(w, "_a.c")
    build_static_lib(w, "alpha", ["_a.o"])
    (w / "libalpha.a").rename(w / "lib/libalpha.a")
    res = run_tool(["gcc", "-fPIC", "-shared", "-o", "lib/libbeta.so", "_b.c", "-lm"], w)
    if res.returncode != 0:
        raise RuntimeError(res.stderr)
    for f in ("_a.c", "_a.o", "_b.c"):
        (w / f).unlink()


def _verify_98(w: Path, flag: str) -> VerifyResult:
    env = {"LD_LIBRARY_PATH": str(w / "lib")}
    res = verify_binary_output(w, "diamond", expected_exact="42", env=env)
    if not res.passed:
        return res
    if "libbeta.so" not in ldd_output(w, "diamond", env=env):
        return VerifyResult(False, "diamond must dynamically link libbeta.so.")
    return VerifyResult(True, "Diamond build combining -I, .a, .so, and -lm passed!")


def _setup_99(w: Path, flag: str) -> None:
    man_page = (
        '.TH BLINDKEY 1 "2026" "BLP4E" "Boss"\n'
        ".SH NAME\n"
        "blindkey \\- clues for Level 99\n"
        ".SH DESCRIPTION\n"
        "1. Inspect libvault.a with nm to find the unlock symbol name.\n"
        "2. Link your C caller against libvault.a and libgate.so (in ./so_lib).\n"
        "3. Call gate_check(unlock_symbol()) and print the returned string.\n"
    )
    write_files(
        w,
        {
            "docs/man1/blindkey.1": man_page,
            "_vault.c": "int blind_magic_42(void) { return 4242; }\n",
            "_gate.c": (
                "const char *gate_check(int code) {\n"
                f'    return (code == 4242) ? "{flag}" : "DENIED";\n'
                "}\n"
            ),
            "README": "Read `man -M ./docs blindkey`, inspect `libvault.a` and `so_lib/libgate.so` with `nm`, and write `solve99.c` -> `./solve99`.\n",
        },
    )
    build_object(w, "_vault.c")
    build_static_lib(w, "vault", ["_vault.o"])
    (w / "so_lib").mkdir(exist_ok=True)
    build_shared_lib(w, "gate", ["_gate.c"], out_rel="so_lib/libgate.so")
    for f in ("_vault.c", "_vault.o", "_gate.c"):
        (w / f).unlink()


def _verify_99(w: Path, flag: str) -> VerifyResult:
    return verify_binary_output(
        w,
        "solve99",
        expected_exact=flag,
        env={"LD_LIBRARY_PATH": str(w / "so_lib")},
    )


def _setup_100(w: Path, flag: str) -> None:
    write_files(
        w,
        {
            "include/wrox.h": (
                "#ifndef WROX_H\n"
                "#define WROX_H\n"
                "void bill(char *arg);\n"
                "void fred(int arg);\n"
                "double calc_hyp(double a, double b);\n"
                "#endif\n"
            ),
            "src/bill.c": '#include <stdio.h>\n#include "wrox.h"\nvoid bill(char *arg) { printf("bill:%s\\n", arg); }\n',
            "src/fred.c": '#include <stdio.h>\n#include "wrox.h"\nvoid fred(int arg) { printf("fred:%d\\n", arg); }\n',
            "src/calc.c": '#include <math.h>\n#include "wrox.h"\ndouble calc_hyp(double a, double b) { return hypot(a, b); }\n',
            "src/program.c": (
                "#include <stdio.h>\n"
                "#include <stdlib.h>\n"
                '#include "wrox.h"\n'
                "int main(void) {\n"
                '    bill("CHAPTER_1_MASTERED");\n'
                '    printf("hyp=%.0f\\n", calc_hyp(3.0, 4.0));\n'
                "    /* Notice fred() is intentionally NOT called */\n"
                "    exit(0);\n"
                "}\n"
            ),
            "CAPSTONE.txt": (
                "Chapter 1 Final Boss Checklist:\n"
                "1. Compile src/bill.c, src/fred.c, src/calc.c with `-fPIC -c -Iinclude` into `.o` files.\n"
                "2. Archive them into `libwrox.a` (`ar crv libwrox.a bill.o fred.o calc.o`).\n"
                "3. ALSO build shared library `libwrox.so` (`gcc -fPIC -shared -Iinclude -o libwrox.so src/bill.c src/fred.c src/calc.c -lm`).\n"
                "4. Build `./prog_static` linked directly with `libwrox.a` (`gcc -Iinclude -o prog_static src/program.c libwrox.a -lm`) -> verify `fred` is NOT in `nm prog_static`.\n"
                "5. Build `./prog_shared` linked dynamically with `-L. -lwrox -lm` (`gcc -Iinclude -o prog_shared src/program.c -L. -lwrox -lm`).\n"
            ),
        },
    )


def _verify_100(w: Path, flag: str) -> VerifyResult:
    if not (w / "libwrox.a").exists():
        return VerifyResult(False, "Missing static archive `libwrox.a`.")
    if not (w / "libwrox.so").exists():
        return VerifyResult(False, "Missing shared library `libwrox.so`.")

    ar_t = run_tool(["ar", "t", "libwrox.a"], w).stdout
    for obj in ("bill.o", "fred.o", "calc.o"):
        if obj not in ar_t:
            return VerifyResult(False, f"libwrox.a is missing {obj}.")

    expected_out = "bill:CHAPTER_1_MASTERED\nhyp=5"
    r_stat = verify_binary_output(w, "prog_static", expected_exact=expected_out)
    if not r_stat.passed:
        return VerifyResult(False, f"prog_static: {r_stat.message}")
    syms = nm_symbols(w, "prog_static")
    if "fred" in syms:
        return VerifyResult(False, "prog_static included unused `fred` — make sure you linked against `libwrox.a`, not `fred.o`.")

    env = {"LD_LIBRARY_PATH": str(w)}
    r_shr = verify_binary_output(w, "prog_shared", expected_exact=expected_out, env=env)
    if not r_shr.passed:
        return VerifyResult(False, f"prog_shared: {r_shr.message}")
    if "libwrox.so" not in ldd_output(w, "prog_shared", env=env):
        return VerifyResult(False, "prog_shared must dynamically link libwrox.so.")

    return VerifyResult(True, "CHAPTER 1 COMPLETE! All static, shared, header, linker, nm, and ldd checks passed!")


LEVELS: list[LevelSpec] = [
    LevelSpec(
        id=91, stage=STAGE, stage_title=STAGE_TITLE,
        title="Boss 1: Fix the Broken Build Script", mode="build",
        goal="`broken_build.sh` has 4 errors (`-I`, `-L`, static library order, and missing `-lm`). Repair `broken_build.sh` so running it compiles `./app` cleanly.",
        commands=["cat broken_build.sh", "gcc -I./inc -o app main.c -L./lib -lengine -lm"],
        book_ref="Ch 1: Header Files & Library Files (pp. 9–13)",
        hint="Update `broken_build.sh` to: `gcc -I./inc -o app main.c -L./lib -lengine -lm`.",
        setup_fn=_setup_91,
        verify_fn=_verify_91,
        starter_files=["broken_build.sh", "main.c", "inc/engine.h"],
    ),
    LevelSpec(
        id=92, stage=STAGE, stage_title=STAGE_TITLE,
        title="Boss 2: Build a UNIX C Filter", mode="build",
        goal="Following the UNIX Filters philosophy, write `upper_filter.c` -> `./upper_filter` reading `stdin` (`getchar`) and printing uppercase (`toupper`/`putchar`).",
        commands=["gcc -o upper_filter upper_filter.c", "echo 'unix' | ./upper_filter"],
        book_ref="Ch 1: UNIX Philosophy — Filters (p. 2)",
        hint="Loop `while ((c = getchar()) != EOF) putchar(toupper(c));` using `<ctype.h>` and `<stdio.h>`.",
        setup_fn=_setup_92,
        verify_fn=_verify_92,
        starter_files=["TASK.txt"],
    ),
    LevelSpec(
        id=93, stage=STAGE, stage_title=STAGE_TITLE,
        title="Boss 3: Static Archive Surgery", mode="build",
        goal="`libbroken.a` contains `keep.o` (missing source) and a buggy `bad.o`. Fix `bad.c` to return `2`, recompile `bad.o`, update `libbroken.a` via `ar r`, and link `app.c` -> `./app`.",
        commands=["ar t libbroken.a", "gcc -c bad.c", "ar r libbroken.a bad.o", "gcc -o app app.c -L. -lbroken"],
        book_ref="Ch 1: Static Libraries — ar (pp. 11–13)",
        hint="Change `-999` to `2` in `bad.c`, run `gcc -c bad.c && ar r libbroken.a bad.o && gcc -o app app.c -L. -lbroken`.",
        setup_fn=_setup_93,
        verify_fn=_verify_93,
        starter_files=["bad.c", "app.c"],
    ),
    LevelSpec(
        id=94, stage=STAGE, stage_title=STAGE_TITLE,
        title="Boss 4: Shared Library Triage (`ldd`)", mode="investigate",
        goal="`./vault` fails to start! Use `ldd ./vault` to spot the missing soname symlink inside `dyn/`, create the symlink, and run `LD_LIBRARY_PATH=./dyn ./vault`.",
        commands=["ldd ./vault", "ls -l dyn", "ln -s ...", "LD_LIBRARY_PATH=./dyn ./vault"],
        book_ref="Ch 1: Shared Libraries — Symlinks & ldd (p. 14)",
        hint="Run `ln -s libcore.so.2.0.1 dyn/libcore.so.2 && LD_LIBRARY_PATH=./dyn ./vault`.",
        setup_fn=_setup_94,
    ),
    LevelSpec(
        id=95, stage=STAGE, stage_title=STAGE_TITLE,
        title="Boss 5: Symbol Detective (`nm`)", mode="build",
        goal="Compile `mod1.c` and `mod2.c` into `libdet.a`, link `driver.c` -> `./driver` with `-L. -ldet`, and save `nm ./driver > syms.txt` to prove unused `helper_beta` wasn't linked.",
        commands=["gcc -c mod1.c mod2.c", "ar crs libdet.a mod1.o mod2.o", "gcc -o driver driver.c -L. -ldet", "nm ./driver > syms.txt"],
        book_ref="Ch 1: Static Libraries — nm (p. 13)",
        hint="Follow the exact commands listed above.",
        setup_fn=_setup_95,
        verify_fn=_verify_95,
        starter_files=["TASK.txt", "mod1.c", "mod2.c", "driver.c"],
    ),
    LevelSpec(
        id=96, stage=STAGE, stage_title=STAGE_TITLE,
        title="Boss 6: Modularize a Monolith", mode="build",
        goal="Refactor `monolith.c` into reusable components: `api.h`, `api.c` (archived into `libapi.a`), and `client.c` linked with `-L. -lapi` -> `./client`.",
        commands=["gcc -c api.c", "ar crs libapi.a api.o", "gcc -o client client.c -L. -lapi"],
        book_ref="Ch 1: UNIX Philosophy & Static Libraries (pp. 2, 11–13)",
        hint="Move `add_vals` and `mul_vals` into `api.c` with declarations in `api.h`, archive into `libapi.a`, and link `client.c`.",
        setup_fn=_setup_96,
        verify_fn=_verify_96,
        starter_files=["TASK.txt", "monolith.c"],
    ),
    LevelSpec(
        id=97, stage=STAGE, stage_title=STAGE_TITLE,
        title="Boss 7: Strict ANSI C89 Compliance", mode="build",
        goal="Fix `legacy.c` so it compiles with ZERO warnings/errors under `gcc -std=c89 -Wall -Werror -pedantic -o legacy legacy.c`.",
        commands=["gcc -std=c89 -Wall -Werror -pedantic -o legacy legacy.c"],
        book_ref="Ch 1: The C Compiler — c89 & man gcc (pp. 7, 15)",
        hint="Use `/* ... */` comments, explicit `int main(void)`, and `return 0;`.",
        setup_fn=_setup_97,
        verify_fn=_verify_97,
        starter_files=["legacy.c"],
    ),
    LevelSpec(
        id=98, stage=STAGE, stage_title=STAGE_TITLE,
        title="Boss 8: Hybrid `.a` + `.so` + `-lm` Build", mode="build",
        goal="Compile `diamond.c` into `./diamond` using `-I./inc`, static `lib/libalpha.a`, shared `lib/libbeta.so`, and `-lm`.",
        commands=["gcc -I./inc -o diamond diamond.c -L./lib -lalpha -lbeta -lm", "LD_LIBRARY_PATH=./lib ./diamond"],
        book_ref="Ch 1: Development System Roadmap (pp. 8–14)",
        hint="Run `gcc -I./inc -o diamond diamond.c -L./lib -lalpha -lbeta -lm`.",
        setup_fn=_setup_98,
        verify_fn=_verify_98,
        starter_files=["diamond.c", "inc/diamond.h"],
    ),
    LevelSpec(
        id=99, stage=STAGE, stage_title=STAGE_TITLE,
        title="Boss 9: Blind Reverse-Build", mode="hybrid",
        goal="Read `man -M ./docs blindkey`, inspect `libvault.a` and `so_lib/libgate.so` with `nm`, and write `solve99.c` -> `./solve99` linking both to print the flag!",
        commands=["man -M ./docs blindkey", "nm libvault.a", "nm -D so_lib/libgate.so", "gcc -o solve99 solve99.c -L. -lvault -L./so_lib -lgate"],
        book_ref="Ch 1: Full Integration (pp. 9–16)",
        hint="`blind_magic_42()` in `libvault.a` returns `4242`; pass it to `gate_check()` from `so_lib/libgate.so` and run with `LD_LIBRARY_PATH=./so_lib ./solve99`.",
        setup_fn=_setup_99,
        verify_fn=_verify_99,
        starter_files=["README"],
    ),
    LevelSpec(
        id=100, stage=STAGE, stage_title=STAGE_TITLE,
        title="FINAL BOSS: Chapter 1 Capstone", mode="build",
        goal="Complete `CAPSTONE.txt`: build BOTH static `libwrox.a` and shared `libwrox.so` from `src/bill.c`, `src/fred.c`, `src/calc.c` (`-Iinclude`), then build `./prog_static` (selective linking check!) and `./prog_shared` (`ldd` check!).",
        commands=["gcc -fPIC -c -Iinclude ...", "ar crv libwrox.a ...", "gcc -fPIC -shared ...", "nm prog_static", "ldd prog_shared"],
        book_ref="Ch 1: Getting Started — Complete Chapter Summary (pp. 1–16)",
        hint="Follow the 5 numbered steps in `CAPSTONE.txt` carefully!",
        setup_fn=_setup_100,
        verify_fn=_verify_100,
        starter_files=["CAPSTONE.txt", "include/wrox.h", "src/bill.c", "src/fred.c", "src/calc.c", "src/program.c"],
    ),
]
