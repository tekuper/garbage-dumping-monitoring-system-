"""Step 2: turn the detections into a YOLO dataset with a train/val split.

Usage: python src/make_dataset.py --images data/images \
           --detections data/detections.json --out data/yolo

Frames from the same video look almost identical, so whole videos go to either
train or val. File names are expected to look like "video_8_27.jpg".
"""
import argparse
import json
import random
import re
import shutil
from pathlib import Path

from PIL import Image

CLASSES = ["person", "garbage", "litter", "trash"]


def to_yolo(box, width, height):
    """Convert (x_min, y_min, x_max, y_max) in pixels to normalized YOLO format."""
    x_min, y_min, x_max, y_max = box
    return ((x_min + x_max) / 2 / width, (y_min + y_max) / 2 / height,
            (x_max - x_min) / width, (y_max - y_min) / height)


def video_id(filename):
    match = re.match(r"(video_\d+)_", filename)
    return match.group(1) if match else filename


def split_by_video(filenames, val_share=0.2, seed=42):
    """Move whole videos to val until it holds about val_share of the images."""
    videos = sorted({video_id(name) for name in filenames})
    random.Random(seed).shuffle(videos)
    val, target = set(), val_share * len(filenames)
    for video in videos[:-1]:  # always leave at least one video for training
        if len(val) >= target:
            break
        val |= {name for name in filenames if video_id(name) == video}
    return {name: "val" if name in val else "train" for name in filenames}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--images", type=Path, required=True)
    parser.add_argument("--detections", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()

    detections = json.loads(args.detections.read_text())
    splits = split_by_video(sorted(detections))
    for split in ("train", "val"):
        (args.out / split / "images").mkdir(parents=True, exist_ok=True)
        (args.out / split / "labels").mkdir(parents=True, exist_ok=True)

    for name, split in splits.items():
        source = args.images / name
        with Image.open(source) as image:
            width, height = image.size
        lines = [
            " ".join([str(CLASSES.index(d["label"]))]
                     + [f"{v:.6f}" for v in to_yolo(d["bounding_box"], width, height)])
            for d in detections[name] if d["label"] in CLASSES
        ]
        shutil.copy(source, args.out / split / "images" / name)
        label_file = args.out / split / "labels" / f"{Path(name).stem}.txt"
        label_file.write_text("\n".join(lines))

    (args.out / "data.yaml").write_text(
        f"path: {args.out.resolve().as_posix()}\n"
        f"train: train/images\nval: val/images\nnames: {CLASSES}\n")
    counts = list(splits.values())
    print(f"{counts.count('train')} train images, {counts.count('val')} val images")


if __name__ == "__main__":
    main()
