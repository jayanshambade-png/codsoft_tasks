# VisionCaption Studio

Generate captions from uploaded images or the bundled gallery. Compare three beam-search candidates and use the leading caption's hashtags.

## Demo

![Application demo](assets/demo.gif)

## Key Features

- Image upload and sample gallery
- Highlighted primary caption
- Three ranked beam-search candidates
- Generated hashtags and inference timing

## How It Works

A ViT image encoder feeds a GPT-2 text decoder. The captioner uses three beams and returns three ranked sequences. A stopword filter creates unique hashtags from the leading caption.

## Quickstart

From this project folder, install the workspace dependencies and start the app.

```powershell
pip install -r ../requirements.txt
streamlit run app.py
```

The prepared workspace environment can also run the project directly.

```powershell
..\venv\Scripts\python.exe -m streamlit run app.py
```

For a separate checkout of this folder, create a virtual environment and use `pip install -r requirements.txt`.

## Model and gallery

The checkpoint is stored in `model/` and samples in `sample_images/`. When preparing a new checkout, run `python setup_model.py` to fetch the pinned checkpoint. Existing files are checksum-checked and reused. `model_checksums.json` records each file's SHA-256.

Run `python test_captioner.py` to check image validation and caption generation. Image and model credits are in `SOURCES.md` and `licenses/`.
