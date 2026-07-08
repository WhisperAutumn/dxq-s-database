#!/usr/bin/env python3
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

try:
    import matplotlib.pyplot as plt
except ModuleNotFoundError:
    plt = None
else:
    plt.rcParams["font.sans-serif"] = [
        "WenQuanYi Micro Hei",
        "SimHei",
        "Microsoft YaHei",
        "PingFang SC",
        "Heiti SC",
        "Arial Unicode MS",
    ]
    plt.rcParams["axes.unicode_minus"] = False


ROOT = Path(__file__).resolve().parent
NDJSON = ROOT / "passenger-detection.ndjson"
SOURCE_DIR = ROOT / "Data-oms-Unlabelled"
OUTPUT_DIR = ROOT / "Data-oms-Labelled"
PREVIEW_DIR = ROOT / "_label_previews"

FONT_CANDIDATES = [
    Path("C:/Windows/Fonts/msyhbd.ttc"),
    Path("C:/Windows/Fonts/simhei.ttf"),
    Path("C:/Windows/Fonts/msyh.ttc"),
    Path("C:/Windows/Fonts/NotoSansSC-VF.ttf"),
    Path("C:/Windows/Fonts/simsun.ttc"),
]

LABEL_LOCATION = "\u4f4d\u7f6e"
LABEL_FACE_BOX = "\u4eba\u8138\u6846\u5750\u6807"
POS_DRIVER = "\u4e3b\u9a7e"
POS_PASSENGER = "\u526f\u9a7e"
POS_REAR_LEFT = "\u540e\u5de6"
POS_REAR_CENTER = "\u540e\u4e2d"
POS_REAR_RIGHT = "\u540e\u53f3"
POS_UNKNOWN = "\u672a\u77e5"


def load_boxes():
    boxes_by_file = {}
    with NDJSON.open("r", encoding="utf-8") as handle:
        for line in handle:
            record = json.loads(line)
            if record.get("type") != "image":
                continue
            name = record.get("file")
            width = record.get("width")
            height = record.get("height")
            raw_boxes = record.get("annotations", {}).get("boxes", [])
            boxes = []
            for raw in raw_boxes:
                if len(raw) < 5:
                    continue
                _, cx, cy, bw, bh = raw[:5]
                x1 = (cx - bw / 2) * width
                y1 = (cy - bh / 2) * height
                x2 = (cx + bw / 2) * width
                y2 = (cy + bh / 2) * height
                boxes.append((x1, y1, x2, y2))
            boxes_by_file[name] = boxes
    return boxes_by_file


def clamp(value, low, high):
    return max(low, min(high, value))


def head_box_from_person(person_box, width, height):
    x1, y1, x2, y2 = person_box
    bw = x2 - x1
    bh = y2 - y1

    head_w = bw * 0.40
    head_h = bh * 0.23
    cx = (x1 + x2) / 2
    hy1 = y1 + bh * 0.04
    hx1 = cx - head_w / 2
    hx2 = cx + head_w / 2
    hy2 = hy1 + head_h

    return (
        int(round(clamp(hx1, 0, width - 1))),
        int(round(clamp(hy1, 0, height - 1))),
        int(round(clamp(hx2, 0, width - 1))),
        int(round(clamp(hy2, 0, height - 1))),
    )


def load_font(size):
    for path in FONT_CANDIDATES:
        if path.exists():
            return ImageFont.truetype(str(path), size=size)
    return ImageFont.load_default()


def assign_positions(head_boxes, width, height):
    positions = {}
    front = []
    rear = []

    for index, box in enumerate(head_boxes, start=1):
        x1, y1, x2, y2 = box
        cx = (x1 + x2) / 2
        cy = (y1 + y2) / 2
        box_h = y2 - y1
        if cy >= height * 0.48 or box_h >= height * 0.17:
            front.append((index, cx))
        else:
            rear.append((index, cx))

    for index, cx in front:
        positions[index] = POS_PASSENGER if cx < width / 2 else POS_DRIVER

    rear_sorted = sorted(rear, key=lambda item: item[1])
    if len(rear_sorted) == 1:
        index, cx = rear_sorted[0]
        if cx < width * 0.38:
            positions[index] = POS_REAR_LEFT
        elif cx > width * 0.62:
            positions[index] = POS_REAR_RIGHT
        else:
            positions[index] = POS_REAR_CENTER
    elif len(rear_sorted) == 2:
        positions[rear_sorted[0][0]] = POS_REAR_LEFT
        positions[rear_sorted[1][0]] = POS_REAR_RIGHT
    elif len(rear_sorted) >= 3:
        labels = [POS_REAR_LEFT, POS_REAR_CENTER, POS_REAR_RIGHT]
        for item, label in zip(rear_sorted[:3], labels):
            positions[item[0]] = label
        for item in rear_sorted[3:]:
            positions[item[0]] = POS_REAR_RIGHT

    return positions


def overlaps(a, b):
    ax1, ay1, ax2, ay2 = a
    bx1, by1, bx2, by2 = b
    return ax1 < bx2 and ax2 > bx1 and ay1 < by2 and ay2 > by1


def place_label(box, text_w, text_h, image_width, image_height, placed, scale):
    x1, y1, x2, y2 = box
    pad = 5 * scale
    gap = 6 * scale

    candidates = [
        (x2 + gap, y1),
        (x1, y2 + gap),
        (x1, y1 - text_h - gap),
        (x1 - text_w - gap, y1),
        (x2 + gap, y2 - text_h),
        (x1, y1 + pad),
    ]

    for tx, ty in candidates:
        tx = min(max(0, tx), max(0, image_width - text_w - pad))
        ty = min(max(0, ty), max(0, image_height - text_h - pad))
        rect = (tx, ty, tx + text_w, ty + text_h)
        if all(not overlaps(rect, existing) for existing in placed):
            return tx, ty, rect

    tx, ty = candidates[1]
    tx = min(max(0, tx), max(0, image_width - text_w - pad))
    ty = min(max(0, ty), max(0, image_height - text_h - pad))
    return tx, ty, (tx, ty, tx + text_w, ty + text_h)


def draw_label(draw, box, lines, color, font, scale, placed_labels):
    x1, y1, x2, y2 = box
    image_width, image_height = draw.im.size

    draw.rectangle([x1, y1, x2, y2], outline=color, width=3 * scale)

    label = "\n".join(lines)
    text_bbox = draw.multiline_textbbox((0, 0), label, font=font, spacing=4 * scale)
    text_w = text_bbox[2] - text_bbox[0]
    text_h = text_bbox[3] - text_bbox[1]
    tx, ty, label_rect = place_label(
        box, text_w, text_h, image_width, image_height, placed_labels, scale
    )
    placed_labels.append(label_rect)

    draw.multiline_text(
        (tx, ty),
        label,
        fill=color,
        font=font,
        spacing=4 * scale,
        stroke_width=1 * scale,
        stroke_fill=(255, 255, 255),
    )


def label_image(src, dst, person_boxes):
    labels = []
    with Image.open(src) as image:
        image = image.convert("RGB")
        width, height = image.size

        scale = 3
        canvas = image.resize((width * scale, height * scale), Image.Resampling.LANCZOS)
        draw = ImageDraw.Draw(canvas)
        font = load_font(size=22 * scale)
        placed_labels = []

        head_boxes = [
            head_box_from_person(person_box, width, height)
            for person_box in person_boxes
        ]
        positions = assign_positions(head_boxes, width, height)

        for index, head_box in enumerate(head_boxes, start=1):
            x1, y1, x2, y2 = head_box
            face_id = f"Face{index:04d}"
            position = positions.get(index, POS_UNKNOWN)
            lines = [
                f"ID: {face_id}",
                f"{LABEL_LOCATION}: {position}",
            ]
            scaled_box = tuple(value * scale for value in head_box)
            draw_label(draw, scaled_box, lines, (230, 0, 0), font, scale, placed_labels)
            labels.append(
                {
                    "ID": face_id,
                    "id": face_id,
                    LABEL_LOCATION: position,
                    "location": position,
                    LABEL_FACE_BOX: {"x1": x1, "y1": y1, "x2": x2, "y2": y2},
                    "face_box": {"x1": x1, "y1": y1, "x2": x2, "y2": y2},
                }
            )

        image = canvas.resize((width, height), Image.Resampling.LANCZOS)
        image.save(dst, quality=100, subsampling=0)
    return labels


def make_contact_sheet(image_paths, out_path, columns=5, thumb_size=220):
    rows = (len(image_paths) + columns - 1) // columns
    sheet = Image.new("RGB", (columns * thumb_size, rows * (thumb_size + 34)), "white")
    draw = ImageDraw.Draw(sheet)
    font = load_font(size=18)

    for index, path in enumerate(image_paths):
        with Image.open(path) as image:
            image = image.convert("RGB")
            image.thumbnail((thumb_size, thumb_size))
            col = index % columns
            row = index // columns
            x = col * thumb_size + (thumb_size - image.width) // 2
            y = row * (thumb_size + 34)
            sheet.paste(image, (x, y))
            draw.text(
                (col * thumb_size + 4, y + thumb_size + 4),
                f"{index + 1:02d} {path.name[:24]}",
                fill=(0, 0, 0),
                font=font,
            )
    sheet.save(out_path, quality=95)


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    PREVIEW_DIR.mkdir(parents=True, exist_ok=True)

    boxes_by_file = load_boxes()
    source_images = sorted(SOURCE_DIR.glob("*.jpg"), key=lambda path: path.name)[:50]

    labelled_paths = []
    missing_boxes = []
    manifest = []
    for src in source_images:
        boxes = boxes_by_file.get(src.name, [])
        if not boxes:
            missing_boxes.append(src.name)
            continue
        dst = OUTPUT_DIR / src.name
        labels = label_image(src, dst, boxes)
        manifest.append({"file": src.name, "labels": labels})
        labelled_paths.append(dst)

    make_contact_sheet(source_images, PREVIEW_DIR / "first_50_originals.jpg")
    make_contact_sheet(labelled_paths, PREVIEW_DIR / "first_50_labelled.jpg")
    with (OUTPUT_DIR / "_head_labels.json").open("w", encoding="utf-8") as handle:
        json.dump(manifest, handle, ensure_ascii=False, indent=2)

    print(f"source_count={len(source_images)}")
    print(f"labelled_count={len(labelled_paths)}")
    print(f"output_dir={OUTPUT_DIR}")
    print(f"preview_originals={PREVIEW_DIR / 'first_50_originals.jpg'}")
    print(f"preview_labelled={PREVIEW_DIR / 'first_50_labelled.jpg'}")
    print(f"labels_json={OUTPUT_DIR / '_head_labels.json'}")
    if missing_boxes:
        print("missing_boxes:")
        for name in missing_boxes:
            print(name)


if __name__ == "__main__":
    main()
