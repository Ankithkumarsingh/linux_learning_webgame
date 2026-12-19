"""Stage 6 (Levels 51-60): Standard Libraries, -l, -L, Linker Order & nm."""

from __future__ import annotations

from pathlib import Path

from game.helpers import LevelSpec, VerifyResult, build_object, build_static_lib, compile_c, verify_binary_output, write_files

STAGE = 6
STAGE_TITLE = "Libraries, -l, -L & Symbol Inspection (nm)"


def _setup_51(w: Path, flag: str) -> None:
    write_files(
        w,
        {
            "libc_demo.c": (
                "#include <stdio.h>\n"
                "#include <string.h>\n"
                "int main(void) {\n"
                '    printf("strlen=%zu\\n", strlen("POSIX"));\n'
                "    return 0;\n"
                "}\n"
            )
        },
    )


def _verify_51(w: Path, flag: str) -> VerifyResult:
    return verify_binary_output(w, "libc_demo", expected_exact="strlen=5")


def _setup_52(w: Path, flag: str) -> None:
    write_files(
        w,
        {
            "calc.c": (
                "#include <stdio.h>\n"
                "#include <math.h>\n"
                "int main(void) {\n"
                "    double v = sqrt(1764.0);\n"
                '    printf("sqrt=%.0f\\n", v);\n'
                "    return 0;\n"
                "}\n"
            )
        },
    )


def _verify_52(w: Path, flag: str) -> VerifyResult:
    return verify_binary_output(w, "calc", expected_exact="sqrt=42")


def _setup_53(w: Path, flag: str) -> None:
    write_files(
        w,
        {
            "trig.c": (
                "#include <stdio.h>\n"
                "#include <math.h>\n"
                "int main(void) {\n"
                '    printf("cos(0)=%.1f\\n", cos(0.0));\n'
                "    return 0;\n"
                "}\n"
            ),
            "TASK.txt": "Inspect math libs in /usr/lib* (`ls /usr/lib*/libm* 2>/dev/null`), then compile trig.c to ./trig using -lm.\n",
        },
    )


def _verify_53(w: Path, flag: str) -> VerifyResult:
    return verify_binary_output(w, "trig", expected_exact="cos(0)=1.0")


def _setup_54(w: Path, flag: str) -> None:
    write_files(
        w,
        {
            "_m.c": 'int magic_num(void) { return 777; }\n',
            "app.c": (
                "#include <stdio.h>\n"
                "int magic_num(void);\n"
                "int main(void) { printf(\"%d\\n\", magic_num()); return 0; }\n"
            ),
            "TASK.txt": "A library was wrongly named `mystery.a`. Rename it to follow the `lib<name>.a` convention (`libmystery.a`) and link app.c with `-L. -lmystery` -> `./app`.\n",
        },
    )
    build_object(w, "_m.c")
    build_static_lib(w, "mystery", ["_m.o"])
    (w / "libmystery.a").rename(w / "mystery.a")
    (w / "_m.c").unlink()
    (w / "_m.o").unlink()


def _verify_54(w: Path, flag: str) -> VerifyResult:
    if not (w / "libmystery.a").exists():
        return VerifyResult(False, "Rename mystery.a to libmystery.a first.")
    return verify_binary_output(w, "app", expected_exact="777")


def _setup_55(w: Path, flag: str) -> None:
    write_files(
        w,
        {
            "vault_lib/_v.c": f'const char *vault_key(void) {{ return "{flag}"; }}\n',
            "client.c": (
                "#include <stdio.h>\n"
                "const char *vault_key(void);\n"
                "int main(void) {\n"
                '    puts(vault_key());\n'
                "    return 0;\n"
                "}\n"
            ),
        },
    )
    build_object(w, "vault_lib/_v.c")
    (w / "_v.o").rename(w / "vault_lib/_v.o")
    build_static_lib(w, "vault", ["vault_lib/_v.o"])
    (w / "libvault.a").rename(w / "vault_lib/libvault.a")
    (w / "vault_lib/_v.c").unlink()
    (w / "vault_lib/_v.o").unlink()


def _verify_55(w: Path, flag: str) -> VerifyResult:
    return verify_binary_output(w, "client", expected_exact=flag)


def _setup_56(w: Path, flag: str) -> None:
    write_files(
        w,
        {
            "_o.c": 'int order_ok(void) { return 99; }\n',
            "main.c": (
                "#include <stdio.h>\n"
                "int order_ok(void);\n"
                "int main(void) { printf(\"ORDER=%d\\n\", order_ok()); return 0; }\n"
            ),
            "TASK.txt": (
                "Try `gcc -o app -L. -lorder main.c` and watch the GNU linker fail!\n"
                "Static libraries must come AFTER the object/source files that depend on them.\n"
                "Compile `./app` with `main.c` before `-lorder`.\n"
            ),
        },
    )
    build_object(w, "_o.c")
    build_static_lib(w, "order", ["_o.o"])
    (w / "_o.c").unlink()
    (w / "_o.o").unlink()


def _verify_56(w: Path, flag: str) -> VerifyResult:
    return verify_binary_output(w, "app", expected_exact="ORDER=99")


def _setup_57(w: Path, flag: str) -> None:
    write_files(
        w,
        {
            "libs1/_a.c": "int alpha_val(void) { return 30; }\n",
            "libs2/_b.c": "int beta_val(void) { return 12; }\n",
            "main.c": (
                "#include <stdio.h>\n"
                "int alpha_val(void);\n"
                "int beta_val(void);\n"
                "int main(void) { printf(\"%d\\n\", alpha_val() + beta_val()); return 0; }\n"
            ),
        },
    )
    build_object(w, "libs1/_a.c")
    (w / "_a.o").rename(w / "libs1/_a.o")
    build_static_lib(w, "alpha", ["libs1/_a.o"])
    (w / "libalpha.a").rename(w / "libs1/libalpha.a")

    build_object(w, "libs2/_b.c")
    (w / "_b.o").rename(w / "libs2/_b.o")
    build_static_lib(w, "beta", ["libs2/_b.o"])
    (w / "libbeta.a").rename(w / "libs2/libbeta.a")

    for p in ("libs1/_a.c", "libs1/_a.o", "libs2/_b.c", "libs2/_b.o"):
        (w / p).unlink()


def _verify_57(w: Path, flag: str) -> VerifyResult:
    return verify_binary_output(w, "combo", expected_exact="42")


def _setup_58(w: Path, flag: str) -> None:
    write_files(
        w,
        {
            "_sec.c": (
                "int decoy_func(void) { return 0; }\n"
                f'const char *reveal_blp_cipher_99(void) {{ return "{flag}"; }}\n'
            ),
            "caller.c": (
                "#include <stdio.h>\n"
                "/* Run `nm libsecret.a` to find the undocumented function name, declare it, call it, and compile to ./caller */\n"
                "int main(void) {\n"
                "    return 0;\n"
                "}\n"
            ),
        },
    )
    build_object(w, "_sec.c")
    build_static_lib(w, "secret", ["_sec.o"])
    (w / "_sec.c").unlink()
    (w / "_sec.o").unlink()


def _verify_58(w: Path, flag: str) -> VerifyResult:
    return verify_binary_output(w, "caller", expected_substring=flag)


def _setup_59(w: Path, flag: str) -> None:
    write_files(
        w,
        {
            "_u.c": (
                "int external_helper(void);\n"
                "int entry_step(void) { return external_helper() + 1; }\n"
            ),
            "_d.c": "int external_helper(void) { return 41; }\n",
            "TASK.txt": (
                "Run `nm` on `need_sym.o` and `provide_sym.o`.\n"
                "Notice which symbol is `U` (undefined) in `need_sym.o` and `T` (text/defined) in `provide_sym.o`.\n"
                f"When linked into `prog` (with a small main.c calling entry_step()), the answer is 42.\n"
            ),
            "main.c": (
                "#include <stdio.h>\n"
                "int entry_step(void);\n"
                "int main(void) { printf(\"%d\\n\", entry_step()); return 0; }\n"
            ),
        },
    )
    build_object(w, "_u.c")
    (w / "_u.o").rename(w / "need_sym.o")
    build_object(w, "_d.c")
    (w / "_d.o").rename(w / "provide_sym.o")
    (w / "_u.c").unlink()
    (w / "_d.c").unlink()


def _verify_59(w: Path, flag: str) -> VerifyResult:
    return verify_binary_output(w, "prog", expected_exact="42")


def _setup_60(w: Path, flag: str) -> None:
    write_files(
        w,
        {
            "hidden_inc/cipher.h": "const char *unlock_stage6(int code);\n",
            "_c.c": (
                "#include <stddef.h>\n"
                "const char *unlock_stage6(int code) {\n"
                f'    return (code == 1337) ? "{flag}" : "LOCKED";\n'
                "}\n"
            ),
            "unlock.c": (
                "#include <stdio.h>\n"
                '#include "cipher.h"\n'
                "int main(void) {\n"
                "    /* Pass 1337 to unlock_stage6 and compile to ./unlock with -I and -L -l */\n"
                '    puts(unlock_stage6(0));\n'
                "    return 0;\n"
                "}\n"
            ),
        },
    )
    build_object(w, "_c.c")
    build_static_lib(w, "cipher", ["_c.o"])
    (w / "hidden_lib").mkdir(exist_ok=True)
    (w / "libcipher.a").rename(w / "hidden_lib/libcipher.a")
    (w / "_c.c").unlink()
    (w / "_c.o").unlink()


def _verify_60(w: Path, flag: str) -> VerifyResult:
    return verify_binary_output(w, "unlock", expected_exact=flag)


LEVELS: list[LevelSpec] = [
    LevelSpec(
        id=51, stage=STAGE, stage_title=STAGE_TITLE,
        title="Default Standard C Library (`libc`)", mode="build",
        goal="Compile `libc_demo.c` into `./libc_demo` WITHOUT any `-l` flag. GCC links `libc` automatically!",
        commands=["gcc -o libc_demo libc_demo.c", "./libc_demo"],
        book_ref="Ch 1: Library Files (p. 10)",
        hint="Run `gcc -o libc_demo libc_demo.c`.",
        setup_fn=_setup_51,
        verify_fn=_verify_51,
        starter_files=["libc_demo.c"],
    ),
    LevelSpec(
        id=52, stage=STAGE, stage_title=STAGE_TITLE,
        title="Linking the Math Library (`-lm`)", mode="build",
        goal="`calc.c` uses `sqrt()`. Compiling without `-lm` gives `undefined reference to 'sqrt'`. Compile `calc.c` into `./calc` with `-lm`.",
        commands=["gcc -o calc calc.c -lm", "./calc"],
        book_ref="Ch 1: Library Files — -lm Shorthand (p. 10)",
        hint="Run `gcc -o calc calc.c -lm`.",
        setup_fn=_setup_52,
        verify_fn=_verify_52,
        starter_files=["calc.c"],
    ),
    LevelSpec(
        id=53, stage=STAGE, stage_title=STAGE_TITLE,
        title="Standard Library Paths & `-lm`", mode="build",
        goal="Inspect math library files under `/usr/lib` (`ls /usr/lib*/libm*`), then compile `trig.c` into `./trig` using `-lm`.",
        commands=["ls /usr/lib*/libm*", "gcc -o trig trig.c -lm"],
        book_ref="Ch 1: Library Files (p. 10)",
        hint="Run `gcc -o trig trig.c -lm`.",
        setup_fn=_setup_53,
        verify_fn=_verify_53,
        starter_files=["TASK.txt", "trig.c"],
    ),
    LevelSpec(
        id=54, stage=STAGE, stage_title=STAGE_TITLE,
        title="The `lib<name>.a` Naming Rule", mode="build",
        goal="GCC's `-l<name>` requires the archive filename to start with `lib` and end with `.a` or `.so`. Rename `mystery.a` -> `libmystery.a` and link `app.c` into `./app`.",
        commands=["mv mystery.a libmystery.a", "gcc -o app app.c -L. -lmystery"],
        book_ref="Ch 1: Library Files — Naming Convention (p. 10)",
        hint="Run `mv mystery.a libmystery.a && gcc -o app app.c -L. -lmystery`.",
        setup_fn=_setup_54,
        verify_fn=_verify_54,
        starter_files=["TASK.txt", "app.c"],
    ),
    LevelSpec(
        id=55, stage=STAGE, stage_title=STAGE_TITLE,
        title="Custom Library Directories (`-L`)", mode="hybrid",
        goal="`libvault.a` lives inside `vault_lib/`. Compile `client.c` into `./client` using `-L./vault_lib -lvault`, then run `./client`!",
        commands=["gcc -o client client.c -L./vault_lib -lvault", "./client"],
        book_ref="Ch 1: Library Files — The -L Flag (p. 10)",
        hint="Run `gcc -o client client.c -L./vault_lib -lvault`.",
        setup_fn=_setup_55,
        verify_fn=_verify_55,
        starter_files=["client.c"],
    ),
    LevelSpec(
        id=56, stage=STAGE, stage_title=STAGE_TITLE,
        title="Static Linker Argument Order", mode="build",
        goal="Static libraries on the command line must follow the `.c`/`.o` files that reference them. Link `main.c` with `liborder.a` into `./app`.",
        commands=["gcc -o app main.c -L. -lorder"],
        book_ref="Ch 1: Static Libraries — -L. -lfoo (p. 13)",
        hint="Put `main.c` BEFORE `-L. -lorder`.",
        setup_fn=_setup_56,
        verify_fn=_verify_56,
        starter_files=["TASK.txt", "main.c"],
    ),
    LevelSpec(
        id=57, stage=STAGE, stage_title=STAGE_TITLE,
        title="Linking Multiple `-L` Directories", mode="build",
        goal="Link `main.c` against `libs1/libalpha.a` and `libs2/libbeta.a` to build `./combo`.",
        commands=["gcc -o combo main.c -L./libs1 -L./libs2 -lalpha -lbeta"],
        book_ref="Ch 1: Library Files — -L & -l (p. 10)",
        hint="Run `gcc -o combo main.c -L./libs1 -L./libs2 -lalpha -lbeta`.",
        setup_fn=_setup_57,
        verify_fn=_verify_57,
        starter_files=["main.c"],
    ),
    LevelSpec(
        id=58, stage=STAGE, stage_title=STAGE_TITLE,
        title="Discovering Symbols with `nm`", mode="hybrid",
        goal="Use `nm libsecret.a` to discover the hidden function name inside `libsecret.a`, call it from `caller.c`, and compile to `./caller`!",
        commands=["nm libsecret.a", "gcc -o caller caller.c -L. -lsecret", "./caller"],
        book_ref="Ch 1: Static Libraries — Using nm (p. 13)",
        hint="Run `nm libsecret.a`, declare `const char *reveal_blp_cipher_99(void);` in `caller.c`, print it, and link `-L. -lsecret`.",
        setup_fn=_setup_58,
        verify_fn=_verify_58,
        starter_files=["caller.c"],
    ),
    LevelSpec(
        id=59, stage=STAGE, stage_title=STAGE_TITLE,
        title="`nm` Defined (`T`) vs Undefined (`U`) Symbols", mode="build",
        goal="Inspect `need_sym.o` and `provide_sym.o` with `nm` to see `U` vs `T` symbols, then link `main.c`, `need_sym.o`, and `provide_sym.o` into `./prog`.",
        commands=["nm need_sym.o", "nm provide_sym.o", "gcc -o prog main.c need_sym.o provide_sym.o"],
        book_ref="Ch 1: Static Libraries — Using nm (p. 13)",
        hint="Run `gcc -o prog main.c need_sym.o provide_sym.o`.",
        setup_fn=_setup_59,
        verify_fn=_verify_59,
        starter_files=["TASK.txt", "main.c"],
    ),
    LevelSpec(
        id=60, stage=STAGE, stage_title=STAGE_TITLE,
        title="Stage 6 Checkpoint: `-I`, `-L`, `-l` Integration", mode="hybrid",
        goal="Edit `unlock.c` to pass `1337` to `unlock_stage6()`, and compile `./unlock` using `-I./hidden_inc` and `-L./hidden_lib -lcipher`.",
        commands=["gcc -I./hidden_inc -o unlock unlock.c -L./hidden_lib -lcipher", "./unlock"],
        book_ref="Ch 1: Header Files & Library Files (pp. 9–13)",
        hint="Change `unlock_stage6(0)` to `unlock_stage6(1337)` in `unlock.c` and link with `-I./hidden_inc -L./hidden_lib -lcipher`.",
        setup_fn=_setup_60,
        verify_fn=_verify_60,
        starter_files=["unlock.c"],
    ),
]
