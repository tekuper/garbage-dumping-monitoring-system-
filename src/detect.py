"""Step 4: run a trained model on an image and save the annotated result.

Usage: python src/detect.py --weights best.pt --image street.jpg
"""
import argparse
from pathlib import Path

from ultralytics import YOLO


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--weights", required=True)
    parser.add_argument("--image", type=Path, required=True)
    args = parser.parse_args()

    result = YOLO(args.weights)(args.image)[0]
    out = args.image.with_name(f"{args.image.stem}_detected.jpg")
    result.save(filename=str(out))
    print(f"{len(result.boxes)} objects found, saved to {out}")


if __name__ == "__main__":
    main()
