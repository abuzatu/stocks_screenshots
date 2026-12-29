"""Find a fills-time string containing '4' and '2'."""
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
            if 975 <= top <= 1020 and re.fullmatch(r"\d{2}:\d{2}", word):
                print(f"{f.split('/')[-1]}: time={word} left={p[6]} top={p[7]}")


if __name__ == "__main__":
    main()