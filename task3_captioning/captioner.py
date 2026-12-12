"""CPU captioning from a project-local checkpoint. No runtime downloads."""

from functools import lru_cache
import os
from pathlib import Path
import re
from time import perf_counter
from PIL import Image, ImageOps, UnidentifiedImageError

os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["TRANSFORMERS_OFFLINE"] = "1"
os.environ["HF_HUB_DISABLE_TELEMETRY"] = "1"
MODEL_DIR = Path(__file__).resolve().parent / "model"
STOPWORDS = {"a", "an", "the", "is", "are", "was", "were", "in", "on", "at", "with", "of", "and", "to", "for", "by"}


@lru_cache(maxsize=1)
def load_model():
    if not (MODEL_DIR / "pytorch_model.bin").is_file():
        raise FileNotFoundError("Caption weights are missing. Run task3_captioning/setup_model.py once while online.")
    import torch
    from transformers import AutoTokenizer, ViTImageProcessor, VisionEncoderDecoderModel
    torch.set_num_threads(min(4, os.cpu_count() or 1))
    processor = ViTImageProcessor.from_pretrained(str(MODEL_DIR), local_files_only=True)
    tokenizer = AutoTokenizer.from_pretrained(str(MODEL_DIR), local_files_only=True)
    model = VisionEncoderDecoderModel.from_pretrained(str(MODEL_DIR), local_files_only=True,
                                                     use_safetensors=False).to("cpu").eval()
    return processor, tokenizer, model


def extract_hashtags(caption):
    words = re.findall(r"[a-z0-9]+", caption.lower())
    return ["#" + word for word in dict.fromkeys(words) if word not in STOPWORDS]


def generate_captions(image_source, resources=None):
    try:
        with Image.open(image_source) as source:
            if source.width * source.height > 25_000_000:
                return {"error": "Image is too large. Use an image under 25 megapixels."}
            image = ImageOps.exif_transpose(source).convert("RGB")
            image.thumbnail((2048, 2048))
    except (OSError, ValueError, TypeError, UnidentifiedImageError, Image.DecompressionBombError):
        return {"error": "Invalid or corrupted image file."}
    try:
        processor, tokenizer, model = resources or load_model()
        import torch
        start = perf_counter()
        pixel_values = processor(images=image, return_tensors="pt").pixel_values.to("cpu")
        with torch.inference_mode():
            outputs = model.generate(pixel_values, max_length=20, num_beams=3,
                                     num_return_sequences=3, do_sample=False,
                                     pad_token_id=tokenizer.eos_token_id)
        captions = [text.strip() for text in tokenizer.batch_decode(outputs, skip_special_tokens=True)]
        return dict(captions=captions, hashtags=extract_hashtags(captions[0]),
                    latency_sec=round(perf_counter() - start, 2), error=None)
    except (OSError, RuntimeError, ValueError) as error:
        return {"error": f"Local caption model could not run: {error}"}


if __name__ == "__main__":
    import sys
    print(generate_captions(sys.argv[1]))
