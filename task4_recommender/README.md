# CineMatch | Movie Discovery

Discover movies from a selection of favorites. Each recommendation includes a match score, shared themes, and filters for decade and rating.

## Demo

![Application demo](assets/demo.gif)

## Key Features

- Curated 60-film catalog
- TF-IDF recommendations from multiple favorites
- Decade and rating filters
- Shared-term explanations and match progress bars

## How It Works

TF-IDF combines repeated genre labels with descriptive themes. The mean vector of selected films forms a preference profile. Cosine similarity ranks eligible films and overlapping terms explain each match. Ratings are fixed catalog values out of ten.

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

## Verification

Run `python test_recommender.py` from this folder.
