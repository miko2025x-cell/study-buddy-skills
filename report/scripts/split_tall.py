"""Split a tall screenshot in two, only at a safe cut line.

Safe cut line = a band of rows that are almost only page background (the
gap between two chat messages, for example). A cut there never goes
through text, an image, a box or a dialog. If there is no such band, it does
not split and says why.

Usage:
  python split_tall.py IMAGE [IMAGE ...]            dry run: decide only
  python split_tall.py --preview DIR IMAGE ...      also save a preview with
                                                    the cut drawn in red
  python split_tall.py --write IMAGE ...            write "<name> (part 1).png"
                                                    and "(part 2)" next to it

The original file is never changed or deleted. Existing part files are
never overwritten.
"""
import argparse
import os
import sys

from collections import Counter

from PIL import Image, ImageChops, ImageDraw

# Decision thresholds
MIN_RATIO = 1.4      # height / width: below this, CSS shrinking is enough
MIN_BAND = 24        # px of background rows needed for a safe cut
SEARCH = (0.30, 0.70)  # look for a cut only in this part of the height
BG_TOLERANCE = 4     # how far a pixel may be from the background colour
BG_SHARE = 0.995     # share of a row that must be background (no box crosses it)
MIN_PART = 0.25      # each part must be at least this share of the height


def background(img):
    """Most common colour on the image's left, right and top edges."""
    rgb = img.convert("RGB")
    w, h = rgb.size
    edge = [rgb.getpixel((x, 0)) for x in range(w)]
    edge += [rgb.getpixel((0, y)) for y in range(h)]
    edge += [rgb.getpixel((w - 1, y)) for y in range(h)]
    return Counter(edge).most_common(1)[0][0]


def background_rows(img):
    """For each row: True if at least BG_SHARE of it is page background.
    A row inside a box, a bubble or a dialog fails, even if it is empty,
    because the box colour differs from the page background."""
    rgb = img.convert("RGB")
    w, h = rgb.size
    bg = Image.new("RGB", (w, h), background(img))
    off = ImageChops.difference(rgb, bg).convert("L").point(
        lambda v: 255 if v > BG_TOLERANCE else 0)
    rows = []
    for y in range(h):
        hist = off.crop((0, y, w, y + 1)).histogram()
        rows.append(hist[0] / w >= BG_SHARE)
    return rows


def find_cut(img, min_ratio=MIN_RATIO):
    """Return (cut_y, band_height, reason). cut_y is None if unsafe."""
    w, h = img.size
    ratio = h / w
    if ratio < min_ratio:
        return None, 0, f"not tall enough (ratio {ratio:.2f} < {min_ratio}); CSS shrinking is enough"

    rows = background_rows(img)
    lo, hi = int(h * SEARCH[0]), int(h * SEARCH[1])
    bands, start = [], None
    for y in range(lo, hi + 1):
        quiet = y < hi and rows[y]
        if quiet and start is None:
            start = y
        elif not quiet and start is not None:
            bands.append((start, y - 1))
            start = None
    bands = [(a, b) for a, b in bands if b - a + 1 >= MIN_BAND]
    if not bands:
        return None, 0, f"no gap of {MIN_BAND}px or more in the middle part; a cut would go through content"

    mid = h / 2
    # prefer tall gaps, then gaps near the middle
    def score(band):
        a, b = band
        return (b - a + 1) - abs((a + b) / 2 - mid) / 20
    a, b = max(bands, key=score)
    cut = (a + b) // 2
    if min(cut, h - cut) < h * MIN_PART:
        return None, 0, "the only safe gap leaves one part too small"
    return cut, b - a + 1, f"safe gap of {b - a + 1}px at y={cut} of {h}"


def part_paths(path):
    base, ext = os.path.splitext(path)
    return f"{base} (part 1){ext}", f"{base} (part 2){ext}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("images", nargs="+")
    ap.add_argument("--preview", metavar="DIR")
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--min-ratio", type=float, default=MIN_RATIO)
    args = ap.parse_args()

    for path in args.images:
        img = Image.open(path)
        cut, band, reason = find_cut(img, args.min_ratio)
        name = os.path.basename(path)
        verdict = "SPLIT" if cut is not None else "KEEP"
        print(f"{verdict}\t{name}\t{img.size[0]}x{img.size[1]}\t{reason}")
        if cut is None:
            continue

        if args.preview:
            os.makedirs(args.preview, exist_ok=True)
            pv = img.convert("RGB")
            d = ImageDraw.Draw(pv)
            d.rectangle((0, cut - band // 2, pv.size[0], cut + band // 2), outline=(255, 0, 0), width=2)
            d.line((0, cut, pv.size[0], cut), fill=(255, 0, 0), width=3)
            pv.save(os.path.join(args.preview, "preview - " + name))

        if args.write:
            p1, p2 = part_paths(path)
            if os.path.exists(p1) or os.path.exists(p2):
                print(f"  skipped: part files already exist for {name}")
                continue
            w, h = img.size
            img.crop((0, 0, w, cut)).save(p1)
            img.crop((0, cut, w, h)).save(p2)
            print(f"  wrote {os.path.basename(p1)} and {os.path.basename(p2)}")


if __name__ == "__main__":
    sys.exit(main())
