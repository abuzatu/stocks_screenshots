"""Check the glyph widths for the digits used in the 5-digit value 17987."""
import json

from utils_tos_screenshots import io, shares

def main():
    cfg = json.load(open("configs/tos/shares.json"))
    spot2 = cfg["spots"][2]
    cache = {}
    for ch in "17987":
        src = spot2["glyph_sources"][ch]
        g = shares._load_glyph(src, cache)
        print(f"  '{ch}': image={src['image'].split('/')[-1]} run={src['run']} "
              f"w={g[2]} h={g[3]} left={g[0]} top={g[1]}")


if __name__ == "__main__":
    main()
