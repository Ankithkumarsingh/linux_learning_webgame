"""Stage 1 (Levels 1-10): UNIX, POSIX, Linux, GNU & the UNIX Philosophy."""

from __future__ import annotations

from pathlib import Path

from game.helpers import LevelSpec, VerifyResult, compile_c, verify_binary_output, write_files

STAGE = 1
STAGE_TITLE = "UNIX, Linux, GNU & Philosophy"


# --- Setup & Verify Helpers ---

def _setup_1(w: Path, flag: str) -> None:
    write_files(w, {"readme.txt": f"Welcome to Beginning Linux Programming!\nYour first key is: {flag}\n"})


def _setup_2(w: Path, flag: str) -> None:
    write_files(
        w,
        {
            "notes.txt": (
                "Linus Torvalds wrote the Linux kernel; the GNU Project supplied tools like gcc, bash, gdb, and make.\n"
                "Find which file inside sysinfo/ belongs to the KERNEL version vs GNU userland.\n"
            ),
            "sysinfo/kernel.txt": "Linux 6.x — freely distributed UNIX-like kernel inspired by Minix.\n",
            "sysinfo/gnu_userland.txt": f"GNU/Linux userland key (GCC + Bash + Coreutils): {flag}\n",
            "sysinfo/proprietary.txt": "Decoy: AIX, HP-UX, Solaris are commercial UNIX variants.\n",
        },
    )


def _setup_3(w: Path, flag: str) -> None:
    write_files(
        w,
        {
            "standards/ieee_p1003.txt": f"POSIX (Portable Operating System Interface) = IEEE P1003.\nSingle UNIX Specification superset key: {flag}\n",
            "standards/bsd.txt": "FreeBSD is a free UNIX-like OS derived from Berkeley UNIX.\n",
            "standards/opengroup.txt": "The Open Group administers the UNIX trademark.\n",
        },
    )


def _setup_4(w: Path, flag: str) -> None:
    lines = [f"2026-12-01 INFO module=net status=ok seq={i}" for i in range(1, 250)]
    lines.insert(137, f"2026-12-01 KISS_ALERT module=auth msg=keep_it_small_and_simple flag={flag}")
    lines.extend([f"2026-12-01 DEBUG module=cache seq={i}" for i in range(250, 400)])
    write_files(w, {"system.log": "\n".join(lines) + "\n"})


def _setup_5(w: Path, flag: str) -> None:
    rows = [f"decoy_{i}:ignore:0000" for i in range(1, 40)]
    rows.insert(19, f"filter_pass:TOKEN:{flag}")
    rows.extend([f"noise_{i}:skip:9999" for i in range(40, 80)])
    write_files(
        w,
        {
            "stream.dat": "\n".join(rows) + "\n",
            "INSTRUCTIONS": "Filter lines containing 'TOKEN', extract field 3 (delimiter ':'), and save ONLY that flag into answer.txt.\n",
        },
    )


def _verify_5(w: Path, flag: str) -> VerifyResult:
    ans = w / "answer.txt"
    if not ans.exists():
        return VerifyResult(False, "Create answer.txt using a pipeline (e.g. grep ... stream.dat | cut -d: -f3 > answer.txt).")
    got = ans.read_text(encoding="utf-8").strip()
    if got == flag:
        return VerifyResult(True, "Nice filter pipeline! Flag matched.")
    return VerifyResult(False, f"answer.txt contains {got!r}, expected the extracted flag token.")


def _setup_6(w: Path, flag: str) -> None:
    write_files(
        w,
        {
            "formats/config.bin": "not_plain_text",
            "formats/settings.conf": f"# Open plain ASCII format config\napp_mode=unix\nsecret_token={flag}\n",
            "formats/README": "UNIX favors open plain-text/ASCII formats so standard tools can inspect them.\nUse `file` to distinguish ASCII text from binary blobs.\n",
        },
    )
    (w / "formats/config.bin").write_bytes(b"\x7fELF\x02\x01\x01\x00" + b"\x00\xff\x12\x34" * 16)


def _setup_7(w: Path, flag: str) -> None:
    write_files(
        w,
        {
            "monolith.txt": "A 10,000-line single-file app with everything glued together.\n",
            "reusable_lib.c": f"/* Reusable dbm-style library component */\nconst char *lib_token(void) {{ return \"{flag}\"; }}\n",
        },
    )


def _setup_8(w: Path, flag: str) -> None:
    write_files(
        w,
        {
            "tools.tsv": (
                "Tool\tLicense\tOrigin\tCode\n"
                "GCC\tGPL\tGNU\tG01\n"
                "GDB\tGPL\tGNU\tG02\n"
                "Bison\tGPL\tGNU\tG03\n"
                f"Emacs\tCopyleft_GPL\tFSF_Stallman\t{flag}\n"
                "Solaris\tProprietary\tSun\tP01\n"
            )
        },
    )


def _setup_9(w: Path, flag: str) -> None:
    write_files(
        w,
        {
            "distros/index.txt": (
                "Red Hat / Fedora -> RPM-based\n"
                "Debian / Ubuntu -> DEB-based\n"
                "SUSE / openSUSE -> RPM-based\n"
                "Slackware / Gentoo -> classic/source-based\n"
                f"distrowatch_ref={flag}\n"
            )
        },
    )


def _setup_10(w: Path, flag: str) -> None:
    part1 = flag[: len(flag) // 2]
    part2 = flag[len(flag) // 2 :]
    write_files(
        w,
        {
            "vault/.hidden_meta": f"PART_A={part1}\n",
            "vault/notes.log": "\n".join([f"line {i} noise" for i in range(60)] + [f"UNIX_FOCUS PART_B={part2}"]),
            "vault/blob.dat": "placeholder",
        },
    )
    (w / "vault/blob.dat").write_bytes(b"\x00\x01\x02\x03DECOY\x00\xff")


LEVELS: list[LevelSpec] = [
    LevelSpec(
        id=1, stage=STAGE, stage_title=STAGE_TITLE,
        title="First Contact", mode="investigate",
        goal="Read the file in your home directory (~) to discover your first flag, then submit it below to unlock Level 2.",
        commands=["ls", "cat"],
        book_ref="Ch 1: Getting Started (p. 1)",
        hint="Run `ls` to see files, then `cat readme.txt`.",
        setup_fn=_setup_1,
    ),
    LevelSpec(
        id=2, stage=STAGE, stage_title=STAGE_TITLE,
        title="Kernel vs GNU Userland", mode="investigate",
        goal="Linux is the kernel, while GNU tools form the userland. Inspect `sysinfo/` and read the file describing GNU/Linux userland.",
        commands=["ls", "cd", "cat"],
        book_ref="Ch 1: What Is Linux? & The GNU Project (pp. 3–4)",
        hint="Run `ls sysinfo` then `cat sysinfo/gnu_userland.txt`.",
        setup_fn=_setup_2,
    ),
    LevelSpec(
        id=3, stage=STAGE, stage_title=STAGE_TITLE,
        title="POSIX & The Single UNIX Specification", mode="investigate",
        goal="Search inside `standards/` for the file mentioning `IEEE P1003` (the POSIX standard) to retrieve the flag.",
        commands=["grep", "cat", "ls"],
        book_ref="Ch 1: A Brief History of UNIX (p. 2)",
        hint="Try `grep -r P1003 standards/`.",
        setup_fn=_setup_3,
    ),
    LevelSpec(
        id=4, stage=STAGE, stage_title=STAGE_TITLE,
        title="UNIX Philosophy: KISS", mode="investigate",
        goal="`system.log` has 400 lines. Following the UNIX KISS principle, use a focused search command to find the `KISS_ALERT` line.",
        commands=["grep", "wc"],
        book_ref="Ch 1: UNIX Philosophy — Simplicity (p. 2)",
        hint="Run `grep KISS_ALERT system.log`.",
        setup_fn=_setup_4,
    ),
    LevelSpec(
        id=5, stage=STAGE, stage_title=STAGE_TITLE,
        title="UNIX Philosophy: Filters & Pipelines", mode="hybrid",
        goal="Use a UNIX filter pipeline on `stream.dat` to find the `TOKEN` line, extract field 3 (colon-delimited), and redirect it into `answer.txt`. Then click Gatekeeper Verify.",
        commands=["grep", "cut", "|", ">", "cat"],
        book_ref="Ch 1: UNIX Philosophy — Filters (p. 2)",
        hint="`grep TOKEN stream.dat | cut -d: -f3 > answer.txt`",
        setup_fn=_setup_5,
        verify_fn=_verify_5,
        starter_files=["INSTRUCTIONS", "stream.dat"],
    ),
    LevelSpec(
        id=6, stage=STAGE, stage_title=STAGE_TITLE,
        title="Open File Formats", mode="investigate",
        goal="In `formats/`, one file is binary and one is an open plain-ASCII configuration file. Identify the ASCII file with `file` and extract `secret_token`.",
        commands=["file", "cat", "grep"],
        book_ref="Ch 1: UNIX Philosophy — Open File Formats (p. 2)",
        hint="Run `file formats/*`, then read `formats/settings.conf`.",
        setup_fn=_setup_6,
    ),
    LevelSpec(
        id=7, stage=STAGE, stage_title=STAGE_TITLE,
        title="Reusable Components", mode="investigate",
        goal="Inspect `reusable_lib.c` to see how modular library code exposes reusable interfaces (like `dbm`) and retrieve the token.",
        commands=["cat", "ls"],
        book_ref="Ch 1: UNIX Philosophy — Reusable Components (p. 2)",
        hint="Run `cat reusable_lib.c`.",
        setup_fn=_setup_7,
    ),
    LevelSpec(
        id=8, stage=STAGE, stage_title=STAGE_TITLE,
        title="GNU, FSF & Copyleft", mode="investigate",
        goal="In `tools.tsv`, locate the entry written by FSF founder Richard Stallman under Copyleft GPL to find the flag.",
        commands=["grep", "cat", "awk"],
        book_ref="Ch 1: The GNU Project and the Free Software Foundation (pp. 3–4)",
        hint="Run `grep Stallman tools.tsv`.",
        setup_fn=_setup_8,
    ),
    LevelSpec(
        id=9, stage=STAGE, stage_title=STAGE_TITLE,
        title="Linux Distributions", mode="investigate",
        goal="Inspect `distros/index.txt` to review major Linux distributions (Red Hat, Fedora, SUSE, Ubuntu, Slackware, Gentoo, Debian) and grab `distrowatch_ref`.",
        commands=["cat", "grep"],
        book_ref="Ch 1: Linux Distributions (p. 4)",
        hint="Run `cat distros/index.txt`.",
        setup_fn=_setup_9,
    ),
    LevelSpec(
        id=10, stage=STAGE, stage_title=STAGE_TITLE,
        title="Stage 1 Checkpoint: Hidden & Open", mode="investigate",
        goal="The flag is split into `PART_A` (inside a hidden dotfile in `vault/`) and `PART_B` (tagged `UNIX_FOCUS` in `vault/notes.log`). Combine both parts without spaces!",
        commands=["ls -la", "grep", "cat"],
        book_ref="Ch 1: Introduction & UNIX Philosophy (pp. 1–4)",
        hint="Run `ls -la vault/` to spot `.hidden_meta` and `grep UNIX_FOCUS vault/notes.log`.",
        setup_fn=_setup_10,
    ),
]
