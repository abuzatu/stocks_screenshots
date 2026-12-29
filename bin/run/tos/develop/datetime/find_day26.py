"""Find screenshots with a date starting with '26' (day 26) in the header."""
import subprocess
import glob
import re


def ocr_tsv(path):
    r = subprocess.run(["tesseract", path, "-", "tsv"], capture_output=True, text=True, timeout=90)
    return r.stdout


def main():
    files = sorted(glob.glob("data/screenshots/tos/demo/*.PNG"))
    for f in files:
        out = ocr_tsv(f)
        for line in out.splitlines():
            p = line.split("\t")
            if len(p) < 12 or p[0] != "5":
                continue
            word = p[11]
            top = int(p[7])
            # header date (y ~340-385)
            if 340 <= top <= 385 and re.fullmatch(r"\d{2}/\d{2}/\d{4},?", word):
                print(f"{f.split('/')[-1]}: date={word} left={p[6]} top={p[7]}")


if __name__ == "__main__":
    main()