"""Find which date/time glyphs are available in the fills font across the corpus."""
import subprocess
import glob
import os
import re


def ocr_tsv(path):
    r = subprocess.run(
        ["tesseract", path, "-", "tsv"],
        capture_output=True, text=True, timeout=90,
    )
    return r.stdout


def main():
    # Collect all date/time strings seen in the fills row (top ~980-1020)
    files = sorted(glob.glob("data/screenshots/tos/demo/*.PNG"))
    date_chars = set()
    time_chars = set()
    for f in files:
        out = ocr_tsv(f)
        for line in out.splitlines():
            p = line.split("\t")
            if len(p) < 12 or p[0] != "5":
                continue
            word = p[11]
            top = int(p[7])
            if 975 <= top <= 1020:
                if re.fullmatch(r"\d{2}/\d{2}/\d{4},?", word):
                    date_chars.update(word)
                elif re.fullmatch(r"\d{2}:\d{2}", word):
                    time_chars.update(word)

    print("date chars seen in fills font:", sorted(date_chars))
    print("time chars seen in fills font:", sorted(time_chars))

    # What the target values need
    target_date = "26/12/2026,"
    target_time = "14:32"
    need_date = set(target_date)
    need_time = set(target_time)
    print("\ntarget date", target_date, "needs:", sorted(need_date))
    print("target time", target_time, "needs:", sorted(need_time))
    print("\nmissing date chars:", sorted(need_date - date_chars))
    print("missing time chars:", sorted(need_time - time_chars))


if __name__ == "__main__":
    main()