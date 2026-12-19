#!/usr/bin/env python3
"""End-to-end verification: locks, solves all 100 Chapter 1 levels sequentially, and checks HTTP API."""

from __future__ import annotations

import json
import re
import sys
import tempfile
import threading
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from game.ch01 import load_ch01_levels
from game.engine import GameEngine

FLAG_RE = re.compile(r"BLP1\{ch01_L\d{3}_[0-9a-f]+\}")


def extract_flag(text: str) -> str:
    m = FLAG_RE.search(text)
    if not m:
        raise AssertionError(f"Could not find flag in output:\n{text}")
    return m.group(0)


def solve_level(eng: GameEngine, lvl: int) -> str:
    """Solve level `lvl` using real sandbox commands/files and return its flag."""
    def sh(cmd: str) -> str:
        res = eng.exec_command(lvl, cmd)
        if res["exit_code"] != 0 and "usage" not in res["stdout"].lower():
            # Allow checking stderr in specific cases if needed
            pass
        return res["stdout"] + "\n" + res["stderr"]

    def wf(path: str, content: str) -> None:
        eng.write_file(lvl, path, content)

    def vfy() -> str:
        res = eng.verify_level(lvl)
        assert res["passed"], f"Level {lvl} verify failed: {res['message']}"
        return res["flag"]

    # Stage 1
    if lvl == 1:
        return extract_flag(sh("cat readme.txt"))
    if lvl == 2:
        return extract_flag(sh("cat sysinfo/gnu_userland.txt"))
    if lvl == 3:
        sh("grep -r P1003 standards/")
        return extract_flag(sh("cat standards/ieee_p1003.txt"))
    if lvl == 4:
        return extract_flag(sh("grep KISS_ALERT system.log"))
    if lvl == 5:
        sh("grep TOKEN stream.dat | cut -d: -f3 > answer.txt")
        return vfy()
    if lvl == 6:
        return extract_flag(sh("cat formats/settings.conf"))
    if lvl == 7:
        return extract_flag(sh("cat reusable_lib.c"))
    if lvl == 8:
        return extract_flag(sh("grep Stallman tools.tsv"))
    if lvl == 9:
        return extract_flag(sh("cat distros/index.txt"))
    if lvl == 10:
        a = sh("cat vault/.hidden_meta").strip().split("=", 1)[1]
        b = sh("grep UNIX_FOCUS vault/notes.log").strip().split("PART_B=", 1)[1]
        return extract_flag(a + b)

    # Stage 2
    if lvl == 11:
        return extract_flag(sh("./mystery_b"))
    if lvl == 12:
        return extract_flag(sh("./vault"))
    if lvl == 13:
        return extract_flag(sh("./check_me"))
    if lvl == 14:
        return extract_flag(sh("chmod +x unlock_script && ./unlock_script"))
    if lvl == 15:
        return extract_flag(sh("./bin_second/probe"))
    if lvl == 16:
        return extract_flag(sh('export PATH="$PWD/dir_b:$PWD/dir_a:$PATH" && ./run_check.sh'))
    if lvl == 17:
        return extract_flag(sh('export PATH="$PATH:$PWD/tools" && secret_tool'))
    if lvl == 18:
        wf("broken_runner.sh", "#!/bin/sh\n./alpha/beta/gamma/beacon\n")
        return vfy()
    if lvl == 19:
        return extract_flag(sh("cat fhs/opt/vendor/secret.txt"))
    if lvl == 20:
        wf("greeter.c", '#include <stdio.h>\nint main(void){ puts("READY_FROM_C"); return 0; }\n')
        sh("gcc -o greeter greeter.c")
        return vfy()

    # Stage 3
    if lvl == 21:
        return extract_flag(sh("cc -o heritage heritage.c && ./heritage"))
    if lvl == 22:
        sh("gcc mystery.c")
        return vfy()
    if lvl == 23:
        sh("gcc -o beacon greet.c")
        return vfy()
    if lvl == 24:
        wf("hello.c", '#include <stdio.h>\n#include <stdlib.h>\nint main(void){ printf("Hello World\\n"); exit(0); }\n')
        sh("gcc -o hello hello.c")
        return vfy()
    if lvl == 25:
        wf("broken.c", '#include <stdio.h>\n#include <stdlib.h>\nint main(void){ printf("Headers restored!\\n"); exit(EXIT_SUCCESS); }\n')
        sh("gcc -Wall -Werror -o fixed broken.c")
        return vfy()
    if lvl == 26:
        wf("status_check.c", "#include <stdlib.h>\nint main(int argc, char **argv){ if (argc < 2) return EXIT_FAILURE; return 42; }\n")
        sh("gcc -o status_check status_check.c")
        return vfy()
    if lvl == 27:
        out = sh("gcc -E secret_macro.c")
        # Extract the two quoted pieces on the hidden = line
        m = re.search(r'hidden\s*=\s*"([^"]+)"\s*"([^"]+)"', out)
        assert m, f"Unexpected -E output:\n{out}"
        return extract_flag(m.group(1) + m.group(2))
    if lvl == 28:
        sh("gcc -S puzzle.c")
        return vfy()
    if lvl == 29:
        sh("gcc -c module.c")
        return vfy()
    if lvl == 30:
        sh("gcc -E pipeline.c -o pipeline.i && gcc -S pipeline.i -o pipeline.s && gcc -c pipeline.s -o pipeline.o && gcc -o pipeline pipeline.o")
        return vfy()

    # Stage 4
    if lvl == 31:
        return extract_flag(sh("./roadmap/usr/local/bin/local_tool"))
    if lvl == 32:
        return extract_flag(sh("./check_gcc.sh"))
    if lvl == 33:
        return extract_flag(sh("cat x11_notes/history.txt"))
    if lvl == 34:
        sh("mkdir -p home_bin && gcc -o home_bin/mytool mytool.c")
        return vfy()
    if lvl == 35:
        return extract_flag(sh("./inspect_cc.sh"))
    if lvl == 36:
        sh("gcc -o reveal caller_template.c mystery.o")
        return vfy()
    if lvl == 37:
        sh("gcc -o app main.c helper.c")
        return vfy()
    if lvl == 38:
        sh("gcc -o driver driver.c part_a.o part_b.o")
        return vfy()
    if lvl == 39:
        wf("mod_one.c", '#include <stdio.h>\nvoid print_two(void);\nint main(void){ puts("ONE"); print_two(); return 0; }\n')
        wf("mod_two.c", '#include <stdio.h>\nvoid print_two(void){ puts("TWO"); }\n')
        sh("gcc -o combined mod_one.c mod_two.c")
        return vfy()
    if lvl == 40:
        sh("gcc -c mod1.c mod2.c && gcc -o final_app app_main.c mod1.o mod2.o vault_core.o")
        return vfy()

    # Stage 5
    if lvl == 41:
        return extract_flag(sh("./check_exit 0 1"))
    if lvl == 42:
        sh("grep -h 'define.*EXIT_SUCCESS' /usr/include/stdlib.h > exit_line.txt")
        return vfy()
    if lvl == 43:
        return extract_flag(sh("gcc -o sys_hdr_check sys_hdr_check.c && ./sys_hdr_check"))
    if lvl == 44:
        wf("broken_inc.c", '#include <stdio.h>\n#include "local_cfg.h"\nint main(void){ printf("PORT=%d\\n", LOCAL_PORT); return 0; }\n')
        sh("gcc -o fixed_inc broken_inc.c")
        return vfy()
    if lvl == 45:
        wf("lib.h", "void bill(char *);\nvoid fred(int);\n")
        sh("gcc -o program program.c bill.c fred.c")
        return vfy()
    if lvl == 46:
        sh("gcc -I./vendor/include -o use_vendor use_vendor.c")
        return vfy()
    if lvl == 47:
        sh("gcc -I./inc_new -I./inc_old -o app_order main.c")
        return vfy()
    if lvl == 48:
        wf("types.h", "#ifndef TYPES_H\n#define TYPES_H\nstruct Point { int x; int y; };\n#endif\n")
        sh("gcc -o guarded main.c")
        return vfy()
    if lvl == 49:
        wf("fred.c", '#include <stdio.h>\n#include "lib.h"\nvoid fred(int arg){ printf("fred: %d\\n", arg); }\n')
        sh("gcc -Wall -o fixed_sig main.c fred.c")
        return vfy()
    if lvl == 50:
        sh("gcc -Iinclude -o program src/program.c src/bill.c src/fred.c")
        return vfy()

    # Stage 6
    if lvl == 51:
        sh("gcc -o libc_demo libc_demo.c")
        return vfy()
    if lvl == 52:
        sh("gcc -o calc calc.c -lm")
        return vfy()
    if lvl == 53:
        sh("gcc -o trig trig.c -lm")
        return vfy()
    if lvl == 54:
        sh("mv mystery.a libmystery.a && gcc -o app app.c -L. -lmystery")
        return vfy()
    if lvl == 55:
        sh("gcc -o client client.c -L./vault_lib -lvault")
        return vfy()
    if lvl == 56:
        sh("gcc -o app main.c -L. -lorder")
        return vfy()
    if lvl == 57:
        sh("gcc -o combo main.c -L./libs1 -L./libs2 -lalpha -lbeta")
        return vfy()
    if lvl == 58:
        wf("caller.c", '#include <stdio.h>\nconst char *reveal_blp_cipher_99(void);\nint main(void){ puts(reveal_blp_cipher_99()); return 0; }\n')
        sh("gcc -o caller caller.c -L. -lsecret")
        return vfy()
    if lvl == 59:
        sh("gcc -o prog main.c need_sym.o provide_sym.o")
        return vfy()
    if lvl == 60:
        wf("unlock.c", '#include <stdio.h>\n#include "cipher.h"\nint main(void){ puts(unlock_stage6(1337)); return 0; }\n')
        sh("gcc -I./hidden_inc -o unlock unlock.c -L./hidden_lib -lcipher")
        return vfy()

    # Stage 7
    if lvl == 61:
        sh("gcc -c bill.c fred.c")
        return vfy()
    if lvl == 62:
        sh("ar crv libfoo.a bill.o fred.o")
        return vfy()
    if lvl == 63:
        sh("ar t libmystery.a > members.txt")
        return vfy()
    if lvl == 64:
        return extract_flag(sh("ar x libbundle.a && strings secret_mod.o"))
    if lvl == 65:
        wf("auth.c", "int check_auth(void) { return 1; }\n")
        sh("gcc -c auth.c && ar r libauth.a auth.o && gcc -o gate gate.c -L. -lauth")
        return vfy()
    if lvl == 66:
        sh("ranlib libnoidx.a && gcc -o app main.c -L. -lnoidx")
        return vfy()
    if lvl == 67:
        sh("gcc -o program program.c -L. -lfoo")
        return vfy()
    if lvl == 68:
        wf("mod_a.c", "static int counter = 10;\nint get_a(void) { return counter; }\n")
        wf("mod_b.c", "static int counter = 20;\nint get_b(void) { return counter; }\n")
        sh("gcc -c mod_a.c mod_b.c && ar crs libmods.a mod_a.o mod_b.o && gcc -o app main.c -L. -lmods")
        return vfy()
    if lvl == 69:
        sh("gcc -o prog_direct program.c libfoo.a && gcc -o prog_lflag program.c -L. -lfoo")
        return vfy()
    if lvl == 70:
        sh("gcc -c bill.c fred.c token.c && ar crv libblp.a bill.o fred.o token.o && gcc -o program program.c -L. -lblp")
        return vfy()

    # Stage 8
    if lvl == 71:
        sh("gcc -o hello_dyn hello.c")
        return vfy()
    if lvl == 72:
        sh("gcc -fPIC -c shared_mod.c")
        return vfy()
    if lvl == 73:
        sh("gcc -fPIC -shared -o libgreet.so greet.c && gcc -o app app.c -L. -lgreet")
        return vfy()
    if lvl == 74:
        sh("gcc -o dual_app main.c -L. -ldual")
        return vfy()
    if lvl == 75:
        sh("LD_LIBRARY_PATH=. ldd ./target > deps.txt")
        return vfy()
    if lvl == 76:
        return extract_flag(sh("LD_LIBRARY_PATH=./so_dir ./door_app"))
    if lvl == 77:
        sh("gcc -o rpath_app main.c -L./rt_lib -lmyrt -Wl,-rpath,./rt_lib")
        return vfy()
    if lvl == 78:
        return extract_flag(sh("ln -s libver.so.1.0 libs/libver.so.1 && LD_LIBRARY_PATH=./libs ./ver_app"))
    if lvl == 79:
        return extract_flag(sh("cat sim_etc/ld.so.conf"))
    if lvl == 80:
        sh("gcc -fPIC -shared -o libvault.so vault.c && gcc -o client client.c -L. -lvault")
        return vfy()

    # Stage 9
    if lvl == 81:
        return extract_flag(sh("./check_man SYNOPSIS"))
    if lvl == 82:
        sh("man 3 printf | head -n 10 > sec3.txt")
        return vfy()
    if lvl == 83:
        sh("man -k archive | grep -E '^ar\\b' > found.txt")
        return vfy()
    if lvl == 84:
        return extract_flag(sh('./check_path "$(man -w gcc)"'))
    if lvl == 85:
        return extract_flag(sh("./flag_quiz -pedantic"))
    if lvl == 86:
        return extract_flag(sh("./check_info '?'"))
    if lvl == 87:
        sh("info gcc | head -n 20 > gcc_info.txt")
        return vfy()
    if lvl == 88:
        return extract_flag(sh("man -M ./local_man secretcmd"))
    if lvl == 89:
        wf("math_doc.c", '#include <stdio.h>\n#include <math.h>\nint main(void){ printf("%.0f\\n", round(cos(0.0) * 100)); return 0; }\n')
        sh("gcc -o math_doc math_doc.c -lm")
        return vfy()
    if lvl == 90:
        return extract_flag(sh("man -M ./vault_docs blpvault"))

    # Stage 10
    if lvl == 91:
        wf("broken_build.sh", "#!/bin/sh\ngcc -I./inc -o app main.c -L./lib -lengine -lm\n")
        return vfy()
    if lvl == 92:
        wf("upper_filter.c", "#include <stdio.h>\n#include <ctype.h>\nint main(void){ int c; while((c=getchar())!=EOF) putchar(toupper(c)); return 0; }\n")
        sh("gcc -o upper_filter upper_filter.c")
        return vfy()
    if lvl == 93:
        wf("bad.c", "int bad_val(void) { return 2; }\n")
        sh("gcc -c bad.c && ar r libbroken.a bad.o && gcc -o app app.c -L. -lbroken")
        return vfy()
    if lvl == 94:
        return extract_flag(sh("ln -s libcore.so.2.0.1 dyn/libcore.so.2 && LD_LIBRARY_PATH=./dyn ./vault"))
    if lvl == 95:
        sh("gcc -c mod1.c mod2.c && ar crs libdet.a mod1.o mod2.o && gcc -o driver driver.c -L. -ldet && nm ./driver > syms.txt")
        return vfy()
    if lvl == 96:
        wf("api.h", "int add_vals(int a, int b);\nint mul_vals(int a, int b);\n")
        wf("api.c", '#include "api.h"\nint add_vals(int a, int b){ return a+b; }\nint mul_vals(int a, int b){ return a*b; }\n')
        wf("client.c", '#include <stdio.h>\n#include "api.h"\nint main(void){ printf("%d:%d\\n", add_vals(3,4), mul_vals(6,7)); return 0; }\n')
        sh("gcc -c api.c && ar crs libapi.a api.o && gcc -o client client.c -L. -lapi")
        return vfy()
    if lvl == 97:
        wf("legacy.c", '#include <stdio.h>\nint main(void) { printf("ANSI_C89_OK\\n"); return 0; }\n')
        sh("gcc -std=c89 -Wall -Werror -pedantic -o legacy legacy.c")
        return vfy()
    if lvl == 98:
        sh("gcc -I./inc -o diamond diamond.c -L./lib -lalpha -lbeta -lm")
        return vfy()
    if lvl == 99:
        wf("solve99.c", "#include <stdio.h>\nint blind_magic_42(void);\nconst char *gate_check(int);\nint main(void){ puts(gate_check(blind_magic_42())); return 0; }\n")
        sh("gcc -o solve99 solve99.c -L. -lvault -L./so_lib -lgate")
        return vfy()
    if lvl == 100:
        sh(
            "gcc -fPIC -c -Iinclude src/bill.c src/fred.c src/calc.c && "
            "ar crv libwrox.a bill.o fred.o calc.o && "
            "gcc -fPIC -shared -Iinclude -o libwrox.so src/bill.c src/fred.c src/calc.c -lm && "
            "gcc -Iinclude -o prog_static src/program.c libwrox.a -lm && "
            "gcc -Iinclude -o prog_shared src/program.c -L. -lwrox -lm"
        )
        return vfy()

    raise AssertionError(f"Unhandled level {lvl}")


def main() -> None:
    levels = load_ch01_levels()
    assert len(levels) == 100

    with tempfile.TemporaryDirectory() as tmp:
        eng = GameEngine(Path(tmp), levels)

        # Confirm Level 1 unlocked and Levels 2..100 locked
        assert eng.is_unlocked(1)
        for locked_id in range(2, 101):
            assert not eng.is_unlocked(locked_id), f"Level {locked_id} should be locked initially"

        # Solve all 100 sequentially
        for lvl in range(1, 101):
            assert eng.is_unlocked(lvl), f"Level {lvl} should now be unlocked"
            if lvl < 100:
                assert not eng.is_unlocked(lvl + 1), f"Level {lvl + 1} unlocked prematurely!"
            flag = solve_level(eng, lvl)
            res = eng.submit_flag(lvl, flag)
            assert res["correct"], f"Flag rejected on Level {lvl}: {res}"
            print(f"L{lvl:03d} OK -> {flag}")

        summary = eng.list_levels()
        assert summary["solved_count"] == 100
        assert summary["unlocked_max"] == 100
        print("\nALL 100 CHAPTER 1 LEVELS VERIFIED END-TO-END!")


if __name__ == "__main__":
    main()
