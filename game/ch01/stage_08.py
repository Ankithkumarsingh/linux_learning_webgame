"""Stage 8 (Levels 71-80): Shared Libraries (.so), Dynamic Linker (ld.so) & ldd."""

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
    run_tool,
    verify_binary_output,
    write_files,
)

STAGE = 8
STAGE_TITLE = "Shared Libraries (.so), ld.so & ldd"


def _setup_71(w: Path, flag: str) -> None:
    write_files(
        w,
        {
            "hello.c": '#include <stdio.h>\nint main(void) { puts("size check"); return 0; }\n',
            "TASK.txt": "Compile `hello.c` dynamically (`./hello_dyn`) and inspect its dependencies with `ldd ./hello_dyn`.\n",
        },
    )


def _verify_71(w: Path, flag: str) -> VerifyResult:
    res = verify_binary_output(w, "hello_dyn", expected_exact="size check")
    if not res.passed:
        return res
    out = ldd_output(w, "hello_dyn")
    if "libc.so" not in out:
        return VerifyResult(False, f"hello_dyn does not appear dynamically linked to libc.so:\n{out}")
    return VerifyResult(True, f"Dynamically linked binary verified!\n{out.strip()}")


def _setup_72(w: Path, flag: str) -> None:
    write_files(
        w,
        {
            "shared_mod.c": "int pic_value(void) { return 42; }\n",
        },
    )


def _verify_72(w: Path, flag: str) -> VerifyResult:
    obj = w / "shared_mod.o"
    if not obj.exists():
        return VerifyResult(False, "Compile `shared_mod.c` with `gcc -fPIC -c shared_mod.c`.")
    res = run_tool(["readelf", "-r", "shared_mod.o"], w)
    # Just verify it's a valid ELF object and check if PIC was used via compiling into a shared lib cleanly
    so_res = run_tool(["gcc", "-shared", "-o", "_test_pic.so", "shared_mod.o"], w)
    (w / "_test_pic.so").unlink(missing_ok=True)
    if so_res.returncode != 0:
        return VerifyResult(False, f"shared_mod.o cannot link into a shared library (did you pass -fPIC?):\n{so_res.stderr}")
    return VerifyResult(True, "Position-Independent Code (`-fPIC`) object verified!")


def _setup_73(w: Path, flag: str) -> None:
    write_files(
        w,
        {
            "greet.c": 'const char *so_hello(void) { return "SHARED_OK"; }\n',
            "app.c": (
                "#include <stdio.h>\n"
                "const char *so_hello(void);\n"
                "int main(void) { puts(so_hello()); return 0; }\n"
            ),
        },
    )


def _verify_73(w: Path, flag: str) -> VerifyResult:
    if not (w / "libgreet.so").exists():
        return VerifyResult(False, "Build `libgreet.so` using `gcc -fPIC -shared -o libgreet.so greet.c`.")
    res = verify_binary_output(w, "app", expected_exact="SHARED_OK", env={"LD_LIBRARY_PATH": str(w)})
    if not res.passed:
        return res
    if "libgreet.so" not in ldd_output(w, "app", env={"LD_LIBRARY_PATH": str(w)}):
        return VerifyResult(False, "app must dynamically link against libgreet.so.")
    return VerifyResult(True, "Shared library libgreet.so built and dynamically linked!")


def _setup_74(w: Path, flag: str) -> None:
    write_files(
        w,
        {
            "_stat.c": 'const char *which_lib(void) { return "STATIC_A"; }\n',
            "_dyn.c": f'const char *which_lib(void) {{ return "SHARED_SO:{flag}"; }}\n',
            "main.c": (
                "#include <stdio.h>\n"
                "const char *which_lib(void);\n"
                "int main(void) { puts(which_lib()); return 0; }\n"
            ),
            "TASK.txt": (
                "Both `libdual.a` and `libdual.so` exist in `.`!\n"
                "Book note (p. 10): `-ldual` automatically picks the `.so` shared library when present.\n"
                "Compile `main.c` with `-L. -ldual` -> `./dual_app`, then run with `LD_LIBRARY_PATH=. ./dual_app`.\n"
            ),
        },
    )
    build_object(w, "_stat.c")
    build_static_lib(w, "dual", ["_stat.o"])
    build_shared_lib(w, "dual", ["_dyn.c"])
    for f in ("_stat.c", "_stat.o", "_dyn.c"):
        (w / f).unlink()


def _verify_74(w: Path, flag: str) -> VerifyResult:
    return verify_binary_output(w, "dual_app", expected_substring=flag, env={"LD_LIBRARY_PATH": str(w)})


def _setup_75(w: Path, flag: str) -> None:
    write_files(
        w,
        {
            "_probe.c": "int helper_fn(void) { return 1; }\n",
            "target.c": (
                "#include <stdio.h>\n"
                "#include <math.h>\n"
                "int helper_fn(void);\n"
                "int main(void) { printf(\"%.0f %d\\n\", sqrt(9.0), helper_fn()); return 0; }\n"
            ),
        },
    )
    build_shared_lib(w, "probe_dep", ["_probe.c"])
    compile_c(w, ["target.c"], output="target", flags=["-L.", "-lprobe_dep", "-lm"])
    for f in ("_probe.c", "target.c"):
        (w / f).unlink()


def _verify_75(w: Path, flag: str) -> VerifyResult:
    p = w / "deps.txt"
    if not p.exists():
        return VerifyResult(False, "Run `ldd ./target > deps.txt` to record its shared library dependencies.")
    txt = p.read_text(encoding="utf-8")
    if "libprobe_dep.so" in txt and "libm.so" in txt and "libc.so" in txt:
        return VerifyResult(True, "Captured all shared library dependencies via ldd!")
    return VerifyResult(False, "deps.txt must contain ldd output showing libprobe_dep.so, libm.so, and libc.so.")


def _setup_76(w: Path, flag: str) -> None:
    write_files(
        w,
        {
            "so_dir/_door.c": f'const char *open_door(void) {{ return "{flag}"; }}\n',
            "_runner.c": (
                "#include <stdio.h>\n"
                "const char *open_door(void);\n"
                "int main(void) { puts(open_door()); return 0; }\n"
            ),
            "README": "Try running `./door_app` directly vs `LD_LIBRARY_PATH=./so_dir ./door_app`!\n",
        },
    )
    build_shared_lib(w, "door", ["so_dir/_door.c"], out_rel="so_dir/libdoor.so")
    compile_c(w, ["_runner.c"], output="door_app", flags=["-L./so_dir", "-ldoor"])
    (w / "so_dir/_door.c").unlink()
    (w / "_runner.c").unlink()


def _setup_77(w: Path, flag: str) -> None:
    write_files(
        w,
        {
            "rt_lib/_rt.c": 'const char *rt_msg(void) { return "RPATH_OK"; }\n',
            "main.c": (
                "#include <stdio.h>\n"
                "const char *rt_msg(void);\n"
                "int main(void) { puts(rt_msg()); return 0; }\n"
            ),
        },
    )
    build_shared_lib(w, "rt", ["rt_lib/_rt.c"], out_rel="rt_lib/libmyrt.so")
    (w / "rt_lib/_rt.c").unlink()


def _verify_77(w: Path, flag: str) -> VerifyResult:
    # Run WITHOUT LD_LIBRARY_PATH to prove RPATH works!
    return verify_binary_output(w, "rpath_app", expected_exact="RPATH_OK", env={"LD_LIBRARY_PATH": ""})


def _setup_78(w: Path, flag: str) -> None:
    write_files(
        w,
        {
            "libs/_ver.c": f'const char *ver_key(void) {{ return "{flag}"; }}\n',
            "_app.c": (
                "#include <stdio.h>\n"
                "const char *ver_key(void);\n"
                "int main(void) { puts(ver_key()); return 0; }\n"
            ),
            "README": (
                "Book note (p. 14): Linux uses symlinks like `libfoo.so -> libfoo.so.1` for versioning.\n"
                "`./ver_app` expects `libs/libver.so.1` (soname), currently missing! Create the symlink inside `libs/` and run with LD_LIBRARY_PATH=./libs.\n"
            ),
        },
    )
    res = run_tool(
        ["gcc", "-fPIC", "-shared", "-Wl,-soname,libver.so.1", "-o", "libs/libver.so.1.0", "libs/_ver.c"],
        w,
    )
    if res.returncode != 0:
        raise RuntimeError(res.stderr)
    (w / "libs/libver.so").symlink_to("libver.so.1.0")
    compile_c(w, ["_app.c"], output="ver_app", flags=["-L./libs", "-lver"])
    (w / "libs/_ver.c").unlink()
    (w / "_app.c").unlink()


def _setup_79(w: Path, flag: str) -> None:
    write_files(
        w,
        {
            "sim_etc/ld.so.conf": (
                "/usr/local/lib\n"
                "/usr/X11R6/lib\n"
                f"# After editing /etc/ld.so.conf, run ldconfig! key={flag}\n"
            ),
            "README": "Read `sim_etc/ld.so.conf` and run `ldd /bin/ls` to inspect the system dynamic loader (`ld-linux`).\n",
        },
    )


def _setup_80(w: Path, flag: str) -> None:
    write_files(
        w,
        {
            "vault.h": "const char *shared_vault(void);\n",
            "vault.c": f'#include "vault.h"\nconst char *shared_vault(void) {{ return "VAULT_DYNAMIC_OK"; }}\n',
            "client.c": (
                "#include <stdio.h>\n"
                '#include "vault.h"\n'
                "int main(void) { puts(shared_vault()); return 0; }\n"
            ),
        },
    )


def _verify_80(w: Path, flag: str) -> VerifyResult:
    if not (w / "libvault.so").exists():
        return VerifyResult(False, "Build `libvault.so` from `vault.c` using `-fPIC -shared`.")
    res = verify_binary_output(w, "client", expected_exact="VAULT_DYNAMIC_OK", env={"LD_LIBRARY_PATH": str(w)})
    if not res.passed:
        return res
    if "libvault.so" not in ldd_output(w, "client", env={"LD_LIBRARY_PATH": str(w)}):
        return VerifyResult(False, "`client` must dynamically link against `libvault.so`.")
    syms = run_tool(["nm", "-D", "libvault.so"], w).stdout
    if "shared_vault" not in syms:
        return VerifyResult(False, "`shared_vault` symbol missing from `libvault.so`.")
    return VerifyResult(True, "Stage 8 Checkpoint passed! Shared library built, linked, and verified with ldd & nm -D.")


LEVELS: list[LevelSpec] = [
    LevelSpec(
        id=71, stage=STAGE, stage_title=STAGE_TITLE,
        title="Dynamic Linking by Default (`libc.so`)", mode="build",
        goal="Compile `hello.c` into `./hello_dyn` normally. GCC dynamically links `libc.so` by default to save memory and disk space.",
        commands=["gcc -o hello_dyn hello.c", "ldd ./hello_dyn"],
        book_ref="Ch 1: Shared Libraries (pp. 13–14)",
        hint="Run `gcc -o hello_dyn hello.c`.",
        setup_fn=_setup_71,
        verify_fn=_verify_71,
        starter_files=["TASK.txt", "hello.c"],
    ),
    LevelSpec(
        id=72, stage=STAGE, stage_title=STAGE_TITLE,
        title="Position-Independent Code (`-fPIC`)", mode="build",
        goal="Compile `shared_mod.c` into `shared_mod.o` with `-fPIC` so its code can be mapped into any memory address by the dynamic loader.",
        commands=["gcc -fPIC -c shared_mod.c"],
        book_ref="Ch 1: Shared Libraries (pp. 13–14)",
        hint="Run `gcc -fPIC -c shared_mod.c`.",
        setup_fn=_setup_72,
        verify_fn=_verify_72,
        starter_files=["shared_mod.c"],
    ),
    LevelSpec(
        id=73, stage=STAGE, stage_title=STAGE_TITLE,
        title="Building Your First `.so` Shared Library", mode="build",
        goal="Build `libgreet.so` from `greet.c` (`-fPIC -shared`), then link `app.c` against `-L. -lgreet` into `./app`.",
        commands=["gcc -fPIC -shared -o libgreet.so greet.c", "gcc -o app app.c -L. -lgreet", "LD_LIBRARY_PATH=. ./app"],
        book_ref="Ch 1: Shared Libraries (pp. 13–14)",
        hint="Build `libgreet.so` first, then `gcc -o app app.c -L. -lgreet`.",
        setup_fn=_setup_73,
        verify_fn=_verify_73,
        starter_files=["greet.c", "app.c"],
    ),
    LevelSpec(
        id=74, stage=STAGE, stage_title=STAGE_TITLE,
        title="`-l` Prefers `.so` Over `.a`", mode="hybrid",
        goal="Both `libdual.a` and `libdual.so` exist. Compile `main.c` with `-L. -ldual` into `./dual_app` and run `LD_LIBRARY_PATH=. ./dual_app` to confirm `.so` wins!",
        commands=["gcc -o dual_app main.c -L. -ldual", "LD_LIBRARY_PATH=. ./dual_app"],
        book_ref="Ch 1: Library Files — -l Preference (p. 10)",
        hint="Run `gcc -o dual_app main.c -L. -ldual && LD_LIBRARY_PATH=. ./dual_app`.",
        setup_fn=_setup_74,
        verify_fn=_verify_74,
        starter_files=["TASK.txt", "main.c"],
    ),
    LevelSpec(
        id=75, stage=STAGE, stage_title=STAGE_TITLE,
        title="Inspecting Dependencies with `ldd`", mode="build",
        goal="Run `ldd ./target` (checking shared libraries needed by `target`) and redirect the output into `deps.txt`.",
        commands=["ldd ./target > deps.txt", "cat deps.txt"],
        book_ref="Ch 1: Shared Libraries — ldd (p. 14)",
        hint="Run `LD_LIBRARY_PATH=. ldd ./target > deps.txt` (or `ldd ./target > deps.txt`).",
        setup_fn=_setup_75,
        verify_fn=_verify_75,
    ),
    LevelSpec(
        id=76, stage=STAGE, stage_title=STAGE_TITLE,
        title="Runtime Resolution with `LD_LIBRARY_PATH`", mode="investigate",
        goal="Running `./door_app` fails because `libdoor.so` is in `./so_dir`. Tell the dynamic loader where to look at runtime using `LD_LIBRARY_PATH`!",
        commands=["./door_app", "LD_LIBRARY_PATH=./so_dir ./door_app"],
        book_ref="Ch 1: Shared Libraries — Dynamic Loader (p. 14)",
        hint="Run `LD_LIBRARY_PATH=./so_dir ./door_app`.",
        setup_fn=_setup_76,
    ),
    LevelSpec(
        id=77, stage=STAGE, stage_title=STAGE_TITLE,
        title="Embedding Runtime Library Paths (`-Wl,-rpath`)", mode="build",
        goal="Compile `main.c` into `./rpath_app` linked against `rt_lib/libmyrt.so`, embedding `-Wl,-rpath,./rt_lib` so it runs WITHOUT `LD_LIBRARY_PATH`!",
        commands=["gcc -o rpath_app main.c -L./rt_lib -lmyrt -Wl,-rpath,./rt_lib", "./rpath_app"],
        book_ref="Ch 1: Shared Libraries — Dynamic Loader (p. 14)",
        hint="Pass `-Wl,-rpath,./rt_lib` (or `-Wl,-rpath,$PWD/rt_lib`) to `gcc`.",
        setup_fn=_setup_77,
        verify_fn=_verify_77,
        starter_files=["main.c"],
    ),
    LevelSpec(
        id=78, stage=STAGE, stage_title=STAGE_TITLE,
        title="Shared Library Version Symlinks (`.so.N`)", mode="investigate",
        goal="`./ver_app` requires `libver.so.1`, but `libs/` only has `libver.so.1.0` and `libver.so`. Create the missing `libver.so.1` symlink in `libs/` and run `LD_LIBRARY_PATH=./libs ./ver_app`!",
        commands=["ls -l libs", "ln -s libver.so.1.0 libs/libver.so.1", "LD_LIBRARY_PATH=./libs ./ver_app"],
        book_ref="Ch 1: Shared Libraries — Version Symlinks (p. 14)",
        hint="Run `ln -s libver.so.1.0 libs/libver.so.1 && LD_LIBRARY_PATH=./libs ./ver_app`.",
        setup_fn=_setup_78,
    ),
    LevelSpec(
        id=79, stage=STAGE, stage_title=STAGE_TITLE,
        title="`/etc/ld.so.conf`, `ldconfig` & `ld-linux.so`", mode="investigate",
        goal="Inspect `sim_etc/ld.so.conf` and check `ldd /bin/ls` to observe the system dynamic linker (`ld-linux`). Grab the key from `sim_etc/ld.so.conf`.",
        commands=["cat sim_etc/ld.so.conf", "ldd /bin/ls"],
        book_ref="Ch 1: Shared Libraries — /etc/ld.so.conf & ldconfig (p. 14)",
        hint="Run `cat sim_etc/ld.so.conf`.",
        setup_fn=_setup_79,
    ),
    LevelSpec(
        id=80, stage=STAGE, stage_title=STAGE_TITLE,
        title="Stage 8 Checkpoint: Full Shared Library Workflow", mode="build",
        goal="Build `libvault.so` from `vault.c`, compile `client.c` into `./client` linked to `-L. -lvault`, and verify dynamic symbols (`nm -D`) and dependencies (`ldd`).",
        commands=["gcc -fPIC -shared -o libvault.so vault.c", "gcc -o client client.c -L. -lvault", "ldd client", "nm -D libvault.so"],
        book_ref="Ch 1: Shared Libraries (pp. 13–14)",
        hint="Build `libvault.so` with `-fPIC -shared`, then link `client.c` with `-L. -lvault`.",
        setup_fn=_setup_80,
        verify_fn=_verify_80,
        starter_files=["vault.h", "vault.c", "client.c"],
    ),
]
