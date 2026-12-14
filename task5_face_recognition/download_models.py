"""Fetch the official OpenCV Zoo weights once, verifying their SHA-256."""

from pathlib import Path
from download import download_file

REVISION = "48b10fa505aeb51fbd127fc60a5c660040e823b7"
MODEL_DIR = Path(__file__).resolve().parent / "models"
MODELS = {
    "face_detection_yunet_2023mar.onnx": ("face_detection_yunet", "8f2383e4dd3cfbb4553ea8718107fc0423210dc964f9f4280604804ed2552fa4"),
    "face_recognition_sface_2021dec.onnx": ("face_recognition_sface", "0ba9fbfa01b5270c96627c4ef784da859931e02f04419c829e83484087c34e79"),
}


def main():
    for filename, (folder, checksum) in MODELS.items():
        url = f"https://media.githubusercontent.com/media/opencv/opencv_zoo/{REVISION}/models/{folder}/{filename}"
        download_file(url, MODEL_DIR / filename, checksum)
        license_url = f"https://raw.githubusercontent.com/opencv/opencv_zoo/{REVISION}/models/{folder}/LICENSE"
        download_file(license_url, MODEL_DIR / f"{folder}_LICENSE.txt")
    print(f"YuNet and SFace ready locally: {MODEL_DIR}", flush=True)


if __name__ == "__main__":
    main()
