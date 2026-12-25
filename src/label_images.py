"""Step 1: label images with OWLv2 through the Landing AI API.

Usage: python src/label_images.py --images data/images --out data/detections.json
Needs LANDING_AI_KEY and LANDING_AI_URL in .env (see .env.example).
"""
import argparse
import io
import json
import os
from pathlib import Path

import requests
from dotenv import load_dotenv
from PIL import Image

CLASSES = ["person", "garbage", "litter", "trash"]


def detect(path, url, key):
    """Send one image to the API and return its list of detections."""
    buffer = io.BytesIO()
    Image.open(path).convert("RGB").save(buffer, "JPEG")
    response = requests.post(
        url,
        files={"image": (f"{path.stem}.jpg", buffer.getvalue())},
        data={"prompts": CLASSES, "model": "owlv2", "function_name": "owl_v2_video"},
        headers={"Authorization": f"Bearer {key}"},
        timeout=60,
    )
    response.raise_for_status()
    return response.json()["data"][0]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--images", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    load_dotenv()
    url, key = os.environ["LANDING_AI_URL"], os.environ["LANDING_AI_KEY"]

    detections = {}
    for path in sorted(args.images.iterdir()):
        if path.suffix.lower() not in {".jpg", ".jpeg", ".png"}:
            continue
        try:
            detections[path.name] = detect(path, url, key)
        except (requests.RequestException, KeyError, IndexError) as error:
            print(f"Skipped {path.name}: {error}")
    args.out.write_text(json.dumps(detections, indent=2))
    print(f"Labeled {len(detections)} images")


if __name__ == "__main__":
    main()
