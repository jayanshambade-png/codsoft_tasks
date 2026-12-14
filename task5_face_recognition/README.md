# VisionID | Face Detection & Attendance

Detect faces, inspect five-point landmarks, and match enrolled reference photos. Recognized entries appear in a CSV attendance log with timestamps.

## Demo

![Application demo](assets/demo.gif)

## Key Features

- YuNet face boxes and five facial landmarks
- SFace matching with an adjustable threshold
- Bundled reference and sample portraits
- Attendance table with CSV export and log controls

## How It Works

YuNet detects faces and landmarks. SFace aligns each crop and extracts a 128-dimensional embedding. The engine compares each embedding with enrolled references using cosine similarity and records accepted matches. The CSV Confidence field stores this similarity score.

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

## References and attendance

Place reference photos in `known_faces/PersonName/`, with one face per image, then click **Reload Known Faces**. Bundled samples are in `sample_images/`. Adjust **Match Threshold**, then click **Analyze Faces** to compare the photo and record recognized entries.

Models are stored in `models/`. For a new checkout, run `python download_models.py`; existing weights are checksum-checked and reused. Run `python test_face.py` for detection, recognition, landmark, and CSV checks. Credits are in `SOURCES.md` and the model license files.
