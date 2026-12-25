# Garbage Dumping Detection with YOLOv8

A small object detector that finds **people, garbage, litter and trash** in street and campus images, as a first step towards spotting illegal dumping. I labeled the images with a large vision model (OWLv2) and used those labels to train a small, fast one (YOLOv8 nano).

![Detections on a sample image](assets/detection_example.jpg)

## Results

Fine-tuned for 50 epochs and evaluated on 69 validation images with 1,536 labeled objects:

| Class | Precision | Recall | mAP@50 | mAP@50-95 |
|---|---|---|---|---|
| **All** | 0.678 | 0.496 | **0.554** | 0.362 |
| Person | 0.773 | 0.713 | 0.766 | 0.554 |
| Garbage | 0.646 | 0.461 | 0.505 | 0.330 |
| Trash | 0.599 | 0.441 | 0.488 | 0.328 |
| Litter | 0.693 | 0.370 | 0.455 | 0.238 |

Inference takes about **25 ms per image on a laptop CPU** (Intel i9-11980HK), without a GPU. The model has 3 million parameters.

The full training log is in [`notebooks/training_run.ipynb`](notebooks/training_run.ipynb).

## How it works

1. **Label:** OWLv2, called through the Landing AI API, finds the four classes from text prompts, so nobody has to draw boxes by hand.
2. **Convert:** the boxes become a YOLO dataset with an 80/20 split.
3. **Train:** YOLOv8 nano is fine-tuned on about 345 images and exported to ONNX.
4. **Detect:** the small model runs locally, without the API.

## What limits the results

- **The labels are not checked by hand.** The scores show how well YOLO agrees with OWLv2, not with a human.
- **"Garbage", "litter" and "trash" overlap.** Even people would mix them up. Merging them into one class is the first thing I would try.
- **Small objects are hard.** Litter has the lowest recall: the model misses about 6 in 10 pieces.
- **The validation score is probably optimistic.** The original split was random by image, and frames from the same video look alike. `make_dataset.py` now keeps each video in one split. The results above come from the original split, and I have not retrained yet.

## Data

About 345 images from the [Littering dataset](https://universe.roboflow.com/thesis-kztn8/littering-whlsk) by "thesis" on Roboflow Universe, licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). I did not use its original labels (types of littering action). I created new ones for four object classes with OWLv2. The sample image above comes from this dataset, with detection boxes added.

## Run it

```bash
pip install -r requirements.txt
cp .env.example .env        # add your Landing AI key and endpoint URL

python src/label_images.py --images data/images --out data/detections.json
python src/make_dataset.py --images data/images --detections data/detections.json --out data/yolo
python src/train.py --data data/yolo/data.yaml
python src/detect.py --weights path/to/best.pt --image street.jpg
```

The images and trained weights are not included in this repo. The scripts in `src/` are a cleaned-up version of the code used in the notebook.
