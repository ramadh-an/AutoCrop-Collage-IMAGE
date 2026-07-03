import cv2
import numpy as np
import os

INPUT = "input/listshot.png"
OUTPUT = "output"

os.makedirs(OUTPUT, exist_ok=True)

img = cv2.imread(INPUT)

if img is None:
    raise Exception("Image tidak ditemukan.")

height, width = img.shape[:2]

gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

# ==================================================
# Cari separator vertical
# ==================================================

vertical_mean = np.mean(gray, axis=0)

# threshold putih
vertical_mask = vertical_mean > 245

# ==================================================
# Cari separator horizontal
# ==================================================

horizontal_mean = np.mean(gray, axis=1)

horizontal_mask = horizontal_mean > 245

# ==================================================
# Fungsi merge area putih
# ==================================================

def find_separator(mask):

    lines = []

    start = None

    for i, value in enumerate(mask):

        if value and start is None:
            start = i

        elif not value and start is not None:

            center = (start + i) // 2
            lines.append(center)
            start = None

    if start is not None:
        lines.append((start + len(mask)) // 2)

    return lines

xs = find_separator(vertical_mask)
ys = find_separator(horizontal_mask)

# tambah border
xs = [0] + xs + [width]
ys = [0] + ys + [height]

# ==================================================
# Buang separator terlalu dekat
# ==================================================

def clean(points, min_gap=30):

    result=[points[0]]

    for p in points[1:]:

        if p-result[-1] > min_gap:
            result.append(p)

    return result

xs = clean(xs)
ys = clean(ys)

print("Vertical:", xs)
print("Horizontal:", ys)

# ==================================================
# Crop
# ==================================================

margin = 5

count = 1

for r in range(len(ys)-1):

    for c in range(len(xs)-1):

        x1 = xs[c] + margin
        x2 = xs[c+1] - margin

        y1 = ys[r] + margin
        y2 = ys[r+1] - margin

        if x2 <= x1 or y2 <= y1:
            continue

        crop = img[y1:y2, x1:x2]

        if crop.size == 0:
            continue

        cv2.imwrite(
            os.path.join(OUTPUT, f"{count:02d}.png"),
            crop
        )

        print("Saved", count)

        count += 1

print("DONE")