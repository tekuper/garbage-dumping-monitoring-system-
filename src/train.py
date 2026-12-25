"""Step 3: fine-tune YOLOv8 nano, evaluate it and export it to ONNX.

Usage: python src/train.py --data data/yolo/data.yaml
"""
import argparse

from ultralytics import YOLO


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", required=True)
    parser.add_argument("--epochs", type=int, default=50)
    parser.add_argument("--imgsz", type=int, default=640)
    parser.add_argument("--batch", type=int, default=16)
    args = parser.parse_args()

    model = YOLO("yolov8n.pt")  # downloaded automatically
    model.train(data=args.data, epochs=args.epochs, imgsz=args.imgsz,
                batch=args.batch, name="littering_detection")
    metrics = model.val()
    print(f"mAP@50: {metrics.box.map50:.3f}, mAP@50-95: {metrics.box.map:.3f}")
    print("Exported to", model.export(format="onnx"))


if __name__ == "__main__":
    main()
