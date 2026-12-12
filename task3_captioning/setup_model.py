"""One-time online preparation; normal inference is strictly local."""

import json
from pathlib import Path
from download import download_file

MODEL_ID = "nlpconnect/vit-gpt2-image-captioning"
REVISION = "dc68f91c06a1ba6f15268e5b9c13ae7a7c514084"
MODEL_DIR = Path(__file__).resolve().parent / "model"
FILES = ["config.json", "preprocessor_config.json", "tokenizer_config.json",
         "special_tokens_map.json", "vocab.json", "merges.txt", "tokenizer.json",
         "pytorch_model.bin", "README.md"]


def main():
    manifest = json.loads((Path(__file__).resolve().parent / "model_checksums.json").read_text())
    for filename in FILES:
        url = f"https://huggingface.co/{MODEL_ID}/resolve/{REVISION}/{filename}"
        download_file(url, MODEL_DIR / filename, manifest[filename])
    print(f"Caption model ready locally: {MODEL_DIR}", flush=True)


if __name__ == "__main__":
    main()
