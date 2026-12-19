# Beginning Linux Programming — Web Wargame

An [OverTheWire Bandit](https://overthewire.org/wargames/bandit/)-inspired interactive Linux systems programming web wargame built around *Beginning Linux Programming, 4th Edition* (Neil Matthew & Richard Stones).

Each chapter is structured into **100 hands-on sequential levels** across 10 stages. Every level starts **locked** except Level 1—solve the current level in the live Linux terminal and code editor to capture or earn its `BLP1{...}` flag and unlock the next level.

## Implemented Chapters

- **Chapter 1: Getting Started (100 Levels)** — Complete
  1. **Stage 1 (L1–L10):** UNIX, POSIX (`IEEE P1003`), Linux kernel vs. GNU/FSF/GPL, distributions & UNIX philosophy
  2. **Stage 2 (L11–L20):** Extensionless executables & scripts, `./program`, `chmod +x`, `PATH` precedence & `:`, FHS paths, drop-in C replacement
  3. **Stage 3 (L21–L30):** `gcc` / `cc` / `c89`, `a.out`, `-o`, `hello.c`, exit codes, preprocessing (`-E`), assembly (`-S`), compiling (`-c`)
  4. **Stage 4 (L31–L40):** Development system roadmap (`/usr/local/bin`, `/usr/lib/gcc`, X11), `cc` symlinks, `.o` modules, multi-file linking
  5. **Stage 5 (L41–L50):** `/usr/include`, `grep EXIT_`, `<...>` vs. `"..."`, `lib.h` (`bill`/`fred`), `-I` search paths, include guards
  6. **Stage 6 (L51–L60):** `libc`, `-lm`, `lib<name>.a` naming, `-L`, static linker order, symbol inspection with `nm`
  7. **Stage 7 (L61–L70):** Static libraries (`.a`), `ar crv`/`t`/`x`/`r`, `ranlib`, selective static linking, `static` file-scope variables
  8. **Stage 8 (L71–L80):** Shared libraries (`.so`), `-fPIC`, `-shared`, `-l` preference, `ldd`, `LD_LIBRARY_PATH`, `-Wl,-rpath`, `.so.N` symlinks, `ld.so.conf`
  9. **Stage 9 (L81–L90):** `man` sections (`man 1` vs. `man 3`), `apropos`/`man -k`, `man -w`, `info gcc`, custom `man -M` / `MANPATH`
  10. **Stage 10 (L91–L100):** Mastery boss builds, UNIX C filters, archive surgery, `ldd` triage, `-std=c89 -Wall -Werror -pedantic`, and the Chapter 1 Capstone

*(Chapters 2–18 planned next.)*

## Prerequisites

- **OS:** Linux
- **Python:** Python 3.10+ (zero external Python or Node packages required)
- **System Toolchain:** `gcc`, `binutils` (`ar`, `ranlib`, `nm`, `strings`, `readelf`), `ldd`, `file`, `man-db`, `texinfo` (`info`)

## Quick Start

```bash
python3 server.py --port 8080
```

Open `http://127.0.0.1:8080` in your browser.

## Project Structure

```text
.
├── .github/workflows/ci.yml   # Automated CI verification
├── game/
│   ├── engine.py              # Progression, HMAC flags, sandboxes, shell runner
│   ├── helpers.py             # Shared C/library setup & Gatekeeper helpers
│   └── ch01/                  # Chapter 1 curriculum (stage_01.py .. stage_10.py)
├── web/
│   ├── index.html             # Bandit-style web UI
│   ├── style.css              # Dark terminal theme
│   └── app.js                 # Level lock tree, terminal emulator, file editor
├── tests/
│   ├── verify_all_ch01.py     # Solves & verifies all 100 Chapter 1 levels end-to-end
│   └── test_http_api.py       # HTTP API & lock/unlock smoke test
├── server.py                  # ThreadingHTTPServer entrypoint
├── pyproject.toml             # Project metadata & test config
├── .gitignore                 # Excludes runtime state, sandboxes, and local PDFs
└── LICENSE                    # MIT License
```

## Running Tests

```bash
python3 tests/verify_all_ch01.py
python3 tests/test_http_api.py
```

## License

Released under the [MIT License](LICENSE).
# linux_learning_webgame
# linux_learning_webgame
