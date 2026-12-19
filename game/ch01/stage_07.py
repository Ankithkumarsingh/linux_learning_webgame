"""Stage 7 (Levels 61-70): Creating & Managing Static Libraries (.a, ar, ranlib)."""

from __future__ import annotations

from pathlib import Path

from game.helpers import (
    LevelSpec,
    VerifyResult,
    build_object,
    build_static_lib,
    nm_symbols,
    run_tool,
    verify_binary_output,
    write_files,
)

STAGE = 7
STAGE_TITLE = "Static Libraries (.a), ar & ranlib"


def _setup_61(w: Path, flag: str) -> None:
    write_files(
        w,
        {
            "lib.h": "void bill(char *);\nvoid fred(int);\n",
            "bill.c": '#include <stdio.h>\n#include "lib.h"\nvoid bill(char *arg) { printf("bill: we passed %s\\n", arg); }\n',
            "fred.c": '#include <stdio.h>\n#include "lib.h"\nvoid fred(int arg) { printf("fred: we passed %d\\n", arg); }\n',
        },
    )


def _verify_61(w: Path, flag: str) -> VerifyResult:
    for obj in ("bill.o", "fred.o"):
        if not (w / obj).exists():
            return VerifyResult(False, f"Missing {obj}. Run `gcc -c bill.c fred.c`.")
    return VerifyResult(True, "Both bill.o and fred.o compiled cleanly!")


def _setup_62(w: Path, flag: str) -> None:
    _setup_61(w, flag)
    build_object(w, "bill.c")
    build_object(w, "fred.c")


def _verify_62(w: Path, flag: str) -> VerifyResult:
    lib = w / "libfoo.a"
    if not lib.exists():
        return VerifyResult(False, "Create libfoo.a using `ar crv libfoo.a bill.o fred.o`.")
    res = run_tool(["ar", "t", "libfoo.a"], w)
    if "bill.o" not in res.stdout or "fred.o" not in res.stdout:
        return VerifyResult(False, f"libfoo.a must contain both bill.o and fred.o. Current contents:\n{res.stdout}")
    return VerifyResult(True, f"Archive libfoo.a verified:\n{res.stdout.strip()}")


def _setup_63(w: Path, flag: str) -> None:
    write_files(
        w,
        {
            "alpha.c": "int alpha(void) { return 1; }\n",
            "beta.c": f'const char *hidden_member_flag(void) {{ return "{flag}"; }}\n',
            "gamma.c": "int gamma_fn(void) { return 3; }\n",
        },
    )
    for src in ("alpha.c", "beta.c", "gamma.c"):
        build_object(w, src)
    build_static_lib(w, "mystery", ["alpha.o", "beta.o", "gamma.o"])
    for f in ("alpha.c", "beta.c", "gamma.c", "alpha.o", "beta.o", "gamma.o"):
        (w / f).unlink()


def _verify_63(w: Path, flag: str) -> VerifyResult:
    out_file = w / "members.txt"
    if not out_file.exists():
        return VerifyResult(False, "Save `ar t libmystery.a` output into members.txt.")
    txt = out_file.read_text(encoding="utf-8")
    if all(m in txt for m in ("alpha.o", "beta.o", "gamma.o")):
        return VerifyResult(True, "Archive members recorded accurately!")
    return VerifyResult(False, "members.txt must list alpha.o, beta.o, and gamma.o.")


def _setup_64(w: Path, flag: str) -> None:
    write_files(
        w,
        {
            "README": "Extract the object files from `libbundle.a` using `ar x`, then inspect `secret_mod.o` (e.g., `strings` or link it)!\n",
            "secret_mod.c": f'const char *extracted_key = "{flag}";\n',
            "dummy.c": "int dummy_fn(void) { return 0; }\n",
        },
    )
    build_object(w, "secret_mod.c")
    build_object(w, "dummy.c")
    build_static_lib(w, "bundle", ["secret_mod.o", "dummy.o"])
    for f in ("secret_mod.c", "dummy.c", "secret_mod.o", "dummy.o"):
        (w / f).unlink()


def _setup_65(w: Path, flag: str) -> None:
    write_files(
        w,
        {
            "auth.c": "int check_auth(void) { return 0; /* BUG: returns 0 instead of 1 */ }\n",
            "util.c": "int util_ok(void) { return 1; }\n",
            "gate.c": (
                "#include <stdio.h>\n"
                "int check_auth(void);\n"
                "int main(void) {\n"
                '    puts(check_auth() ? "AUTH_GRANTED" : "AUTH_DENIED");\n'
                "    return 0;\n"
                "}\n"
            ),
        },
    )
    build_object(w, "auth.c")
    build_object(w, "util.c")
    build_static_lib(w, "auth", ["auth.o", "util.o"])
    (w / "auth.o").unlink()
    (w / "util.o").unlink()
    (w / "util.c").unlink()


def _verify_65(w: Path, flag: str) -> VerifyResult:
    # Ensure libauth.a was updated and gate links against it
    res = run_tool(["gcc", "-o", "_check_gate", "gate.c", "-L.", "-lauth"], w)
    if res.returncode != 0:
        return VerifyResult(False, f"Could not link gate.c with libauth.a:\n{res.stderr}")
    check = verify_binary_output(w, "_check_gate", expected_exact="AUTH_GRANTED")
    (w / "_check_gate").unlink(missing_ok=True)
    if not check.passed:
        return check
    return verify_binary_output(w, "gate", expected_exact="AUTH_GRANTED")


def _setup_66(w: Path, flag: str) -> None:
    write_files(
        w,
        {
            "mod.c": "int idx_check(void) { return 2026; }\n",
            "main.c": (
                "#include <stdio.h>\n"
                "int idx_check(void);\n"
                "int main(void) { printf(\"%d\\n\", idx_check()); return 0; }\n"
            ),
        },
    )
    build_object(w, "mod.c")
    run_tool(["ar", "cqS", "libnoidx.a", "mod.o"], w)  # 'S' skips symbol index!
    (w / "mod.c").unlink()
    (w / "mod.o").unlink()


def _verify_66(w: Path, flag: str) -> VerifyResult:
    res = run_tool(["nm", "-s", "libnoidx.a"], w)
    if "idx_check in mod.o" not in res.stdout and "Archive index:" not in res.stdout:
        return VerifyResult(False, "Run `ranlib libnoidx.a` to generate the archive symbol index.")
    return verify_binary_output(w, "app", expected_exact="2026")


def _setup_67(w: Path, flag: str) -> None:
    _setup_62(w, flag)
    build_static_lib(w, "foo", ["bill.o", "fred.o"])
    write_files(
        w,
        {
            "program.c": (
                "#include <stdlib.h>\n"
                '#include "lib.h"\n'
                "int main(void) {\n"
                '    bill("Hello World");\n'
                "    exit(0);\n"
                "}\n"
            )
        },
    )


def _verify_67(w: Path, flag: str) -> VerifyResult:
    res = verify_binary_output(w, "program", expected_exact="bill: we passed Hello World")
    if not res.passed:
        return res
    syms = nm_symbols(w, "program")
    if "bill" not in syms:
        return VerifyResult(False, "Symbol 'bill' not found in ./program.")
    if "fred" in syms:
        return VerifyResult(
            False,
            "Symbol 'fred' WAS linked into ./program! Link against libfoo.a (`-L. -lfoo`), not fred.o directly, so only bill is included.",
        )
    return VerifyResult(True, "Verified selective static linking: `bill` is in `./program`, `fred` was excluded!")


def _setup_68(w: Path, flag: str) -> None:
    write_files(
        w,
        {
            "mod_a.c": "int counter = 10;\nint get_a(void) { return counter; }\n",
            "mod_b.c": "int counter = 20;\nint get_b(void) { return counter; }\n",
            "main.c": (
                "#include <stdio.h>\n"
                "int get_a(void);\n"
                "int get_b(void);\n"
                "int main(void) { printf(\"%d,%d\\n\", get_a(), get_b()); return 0; }\n"
            ),
            "TASK.txt": (
                "Book tip (p. 11): Use `static` for internal module variables to avoid symbol collisions!\n"
                "Mark `counter` as `static` in mod_a.c and mod_b.c, archive into `libmods.a`, and link `main.c` -> `./app`.\n"
            ),
        },
    )


def _verify_68(w: Path, flag: str) -> VerifyResult:
    if not (w / "libmods.a").exists():
        return VerifyResult(False, "Archive mod_a.o and mod_b.o into libmods.a.")
    return verify_binary_output(w, "app", expected_exact="10,20")


def _setup_69(w: Path, flag: str) -> None:
    _setup_67(w, flag)


def _verify_69(w: Path, flag: str) -> VerifyResult:
    r1 = verify_binary_output(w, "prog_direct", expected_exact="bill: we passed Hello World")
    if not r1.passed:
        return VerifyResult(False, f"prog_direct: {r1.message}")
    r2 = verify_binary_output(w, "prog_lflag", expected_exact="bill: we passed Hello World")
    if not r2.passed:
        return VerifyResult(False, f"prog_lflag: {r2.message}")
    return VerifyResult(True, "Both direct libfoo.a and `-L. -lfoo` builds work identically!")


def _setup_70(w: Path, flag: str) -> None:
    write_files(
        w,
        {
            "lib.h": "void bill(char *);\nvoid fred(int);\nconst char *blp_token(void);\n",
            "bill.c": '#include <stdio.h>\n#include "lib.h"\nvoid bill(char *arg) { printf("bill:%s\\n", arg); }\n',
            "fred.c": '#include <stdio.h>\n#include "lib.h"\nvoid fred(int arg) { printf("fred:%d\\n", arg); }\n',
            "token.c": f'#include "lib.h"\nconst char *blp_token(void) {{ return "{flag}"; }}\n',
            "program.c": (
                "#include <stdlib.h>\n"
                '#include "lib.h"\n'
                "int main(void) {\n"
                '    bill("BLP");\n'
                "    /* Notice fred() is NOT called! */\n"
                "    exit(0);\n"
                "}\n"
            ),
        },
    )


def _verify_70(w: Path, flag: str) -> VerifyResult:
    if not (w / "libblp.a").exists():
        return VerifyResult(False, "Create static archive `libblp.a` containing bill.o, fred.o, and token.o.")
    ar_t = run_tool(["ar", "t", "libblp.a"], w).stdout
    for obj in ("bill.o", "fred.o", "token.o"):
        if obj not in ar_t:
            return VerifyResult(False, f"libblp.a is missing {obj}.")
    res = verify_binary_output(w, "program", expected_exact="bill:BLP")
    if not res.passed:
        return res
    syms = nm_symbols(w, "program")
    if "fred" in syms:
        return VerifyResult(False, "program should only include bill (not fred) from libblp.a.")
    return VerifyResult(True, "Stage 7 Checkpoint passed! Static library built & selectively linked.")


LEVELS: list[LevelSpec] = [
    LevelSpec(
        id=61, stage=STAGE, stage_title=STAGE_TITLE,
        title="Compiling Library Object Files (`gcc -c`)", mode="build",
        goal="Compile `bill.c` and `fred.c` (from Chapter 1's library example) into `bill.o` and `fred.o` using `gcc -c`.",
        commands=["gcc -c bill.c fred.c", "ls *.o"],
        book_ref="Ch 1: Try It Out — Static Libraries Steps 1–2 (p. 11)",
        hint="Run `gcc -c bill.c fred.c`.",
        setup_fn=_setup_61,
        verify_fn=_verify_61,
        starter_files=["lib.h", "bill.c", "fred.c"],
    ),
    LevelSpec(
        id=62, stage=STAGE, stage_title=STAGE_TITLE,
        title="Archiving with `ar crv`", mode="build",
        goal="Use `ar crv libfoo.a bill.o fred.o` to bundle the two object modules into a static library `libfoo.a`.",
        commands=["ar crv libfoo.a bill.o fred.o", "ar t libfoo.a"],
        book_ref="Ch 1: Static Libraries — Step 6 (p. 12)",
        hint="Run `ar crv libfoo.a bill.o fred.o`.",
        setup_fn=_setup_62,
        verify_fn=_verify_62,
        starter_files=["lib.h", "bill.c", "fred.c"],
    ),
    LevelSpec(
        id=63, stage=STAGE, stage_title=STAGE_TITLE,
        title="Inspecting Archive Contents (`ar t`)", mode="build",
        goal="List the object files inside `libmystery.a` using `ar t` and redirect the list into `members.txt`.",
        commands=["ar t libmystery.a > members.txt"],
        book_ref="Ch 1: Static Libraries — ar Utility (p. 12)",
        hint="Run `ar t libmystery.a > members.txt`.",
        setup_fn=_setup_63,
        verify_fn=_verify_63,
    ),
    LevelSpec(
        id=64, stage=STAGE, stage_title=STAGE_TITLE,
        title="Extracting Members with `ar x`", mode="investigate",
        goal="`libbundle.a` holds `secret_mod.o`. Extract the archive members with `ar x libbundle.a` and read the embedded flag from `secret_mod.o` (e.g., with `strings`).",
        commands=["ar x libbundle.a", "strings secret_mod.o"],
        book_ref="Ch 1: Static Libraries — ar Generic Tool (p. 12)",
        hint="Run `ar x libbundle.a && strings secret_mod.o`.",
        setup_fn=_setup_64,
    ),
    LevelSpec(
        id=65, stage=STAGE, stage_title=STAGE_TITLE,
        title="Replacing a Module Inside `.a` (`ar r`)", mode="build",
        goal="`libauth.a` has a buggy `auth.o` returning `0`. Fix `auth.c` to return `1`, recompile `auth.o`, replace it in `libauth.a` with `ar r`, and link `gate.c` -> `./gate`.",
        commands=["gcc -c auth.c", "ar r libauth.a auth.o", "gcc -o gate gate.c -L. -lauth"],
        book_ref="Ch 1: Static Libraries — Maintaining Archives (pp. 11–12)",
        hint="Edit `auth.c` to `return 1;`, run `gcc -c auth.c && ar r libauth.a auth.o && gcc -o gate gate.c -L. -lauth`.",
        setup_fn=_setup_65,
        verify_fn=_verify_65,
        starter_files=["auth.c", "gate.c"],
    ),
    LevelSpec(
        id=66, stage=STAGE, stage_title=STAGE_TITLE,
        title="Archive Symbol Tables & `ranlib`", mode="build",
        goal="`libnoidx.a` was archived without a symbol index (`ar cqS`). Generate its table of contents with `ranlib libnoidx.a`, then link `main.c` -> `./app`.",
        commands=["ranlib libnoidx.a", "nm -s libnoidx.a", "gcc -o app main.c -L. -lnoidx"],
        book_ref="Ch 1: Static Libraries — Step 7 (ranlib) (p. 12)",
        hint="Run `ranlib libnoidx.a && gcc -o app main.c -L. -lnoidx`.",
        setup_fn=_setup_66,
        verify_fn=_verify_66,
        starter_files=["main.c"],
    ),
    LevelSpec(
        id=67, stage=STAGE, stage_title=STAGE_TITLE,
        title="Selective Linking Proof (`nm program`)", mode="build",
        goal="Book experiment (p. 13): Link `program.c` against `libfoo.a` (`-L. -lfoo`) into `./program`. Verify with `nm program` that `bill` is included while unused `fred` is NOT!",
        commands=["gcc -o program program.c -L. -lfoo", "nm program"],
        book_ref="Ch 1: Static Libraries — Selective Inclusion (p. 13)",
        hint="Run `gcc -o program program.c -L. -lfoo`.",
        setup_fn=_setup_67,
        verify_fn=_verify_67,
        starter_files=["program.c", "lib.h"],
    ),
    LevelSpec(
        id=68, stage=STAGE, stage_title=STAGE_TITLE,
        title="File-Scope `static` Variables in Libraries", mode="build",
        goal="`mod_a.c` and `mod_b.c` both define global `int counter`, causing a duplicate symbol linker error. Mark `counter` `static` in both, build `libmods.a`, and link `main.c` -> `./app`.",
        commands=["gcc -c mod_a.c mod_b.c", "ar crs libmods.a mod_a.o mod_b.o", "gcc -o app main.c -L. -lmods"],
        book_ref="Ch 1: Static Libraries — Internal static Data (p. 11)",
        hint="Prefix `int counter` with `static` in `mod_a.c` and `mod_b.c`.",
        setup_fn=_setup_68,
        verify_fn=_verify_68,
        starter_files=["TASK.txt", "mod_a.c", "mod_b.c", "main.c"],
    ),
    LevelSpec(
        id=69, stage=STAGE, stage_title=STAGE_TITLE,
        title="Direct `.a` Path vs `-L. -lfoo`", mode="build",
        goal="Link `program.c` two ways (as shown on p. 13): once passing `libfoo.a` directly (`./prog_direct`) and once using `-L. -lfoo` (`./prog_lflag`).",
        commands=["gcc -o prog_direct program.c libfoo.a", "gcc -o prog_lflag program.c -L. -lfoo"],
        book_ref="Ch 1: Static Libraries — Linking Methods (p. 13)",
        hint="Compile both `./prog_direct` and `./prog_lflag`.",
        setup_fn=_setup_69,
        verify_fn=_verify_69,
        starter_files=["program.c", "lib.h"],
    ),
    LevelSpec(
        id=70, stage=STAGE, stage_title=STAGE_TITLE,
        title="Stage 7 Checkpoint: Build & Archive `libblp.a`", mode="build",
        goal="Compile `bill.c`, `fred.c`, and `token.c` with `-c`, archive them into `libblp.a` via `ar`, and link `program.c` against `-L. -lblp` into `./program`.",
        commands=["gcc -c bill.c fred.c token.c", "ar crv libblp.a bill.o fred.o token.o", "gcc -o program program.c -L. -lblp"],
        book_ref="Ch 1: Static Libraries Full Walkthrough (pp. 11–13)",
        hint="Compile the three `.c` files with `-c`, archive into `libblp.a`, and link `program.c` with `-L. -lblp`.",
        setup_fn=_setup_70,
        verify_fn=_verify_70,
        starter_files=["lib.h", "bill.c", "fred.c", "token.c", "program.c"],
    ),
]
