"""Analyze date/time positions and glyphs across FILLED screenshots."""
import subprocess
import glob
import os
import re

FILES = [
    "data/screenshots/tos/demo/IMG_9414.PNG",
    "data/screenshots/tos/demo/IMG_9415.PNG",
    "data/screenshots/tos/demo/IMG_9418.PNG",
    "data/screenshots/tos/demo/IMG_9434.PNG",
    "data/screenshots/tos/demo/IMG_9437.PNG",
]


def ocr_tsv(path):
    r = subprocess.run(
        ["tesseract", path, "-", "tsv"],
        capture_output=True, text=True, timeout=90,
    )
    return r.stdout


def main():
    for f in FILES:
        out = ocr_tsv(f)
        dates = []
        times = []
        for line in out.splitlines():
            parts = line.split("\t")
            if len(parts) < 12 or parts[0] != "5":
                continue
            word = parts[11]
            if re.fullmatch(r"\d{2}/\d{2}/\d{4},?", word):
                dates.append((word, parts[6], parts[7], parts[8], parts[9]))
            elif re.fullmatch(r"\d{2}:\d{2}", word):
                times.append((word, parts[6], parts[7], parts[8], parts[9]))
        print(f"===== {os.path.basename(f)} =====")
        for d in dates:
            print(f"  date={d[0]} left={d[1]} top={d[2]} w={d[3]} h={d[4]}")
        for t in times:
            print(f"  time={t[0]} left={t[1]} top={t[2]} w={t[3]} h={t[4]}")


if __name__ == "__main__":
    main()