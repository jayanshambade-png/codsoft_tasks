"""Explainable content similarity over a hand-curated, fixed local catalog."""

from functools import lru_cache
import json
from pathlib import Path
import re
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


@lru_cache(maxsize=1)
def load_catalog():
    movies = json.loads(Path(__file__).with_name("movies.json").read_text(encoding="utf-8"))
    documents = [" ".join(movie["genres"] * 2) + " " + movie["themes"] for movie in movies]
    vectorizer = TfidfVectorizer(stop_words="english")
    matrix = vectorizer.fit_transform(documents)
    return movies, vectorizer, matrix


def recommend_movies(selected_titles, min_rating=0.0, decade="All", top_n=5):
    movies, vectorizer, matrix = load_catalog()
    titles = {movie["title"]: i for i, movie in enumerate(movies)}
    if not isinstance(selected_titles, (list, tuple)) or not selected_titles:
        return {"error": "Choose at least one favorite movie.", "results": []}
    if any(not isinstance(t, str) or t not in titles for t in selected_titles):
        return {"error": "One or more titles are not in the local catalog.", "results": []}
    if not isinstance(min_rating, (int, float)) or not np.isfinite(min_rating) or not 0 <= min_rating <= 10:
        return {"error": "Minimum rating must be between 0 and 10.", "results": []}
    if not isinstance(top_n, int) or isinstance(top_n, bool) or top_n < 1:
        return {"error": "Result count must be a positive integer.", "results": []}
    if decade != "All" and (not isinstance(decade, str) or not re.fullmatch(r"\d{3}0s", decade)):
        return {"error": "Use All or a decade such as 2010s.", "results": []}
    selected = list(dict.fromkeys(selected_titles))
    profile = np.asarray(matrix[[titles[t] for t in selected]].mean(axis=0))
    indices = [i for i, movie in enumerate(movies) if movie["title"] not in selected
               and movie["rating"] >= min_rating
               and (decade == "All" or movie["year"] // 10 * 10 == int(decade[:4]))]
    if not indices:
        return {"error": None, "results": []}
    scores = cosine_similarity(profile, matrix[indices])[0]
    ranked = sorted(zip(indices, scores), key=lambda pair: (-pair[1], movies[pair[0]]["title"]))[:top_n]
    terms = vectorizer.get_feature_names_out()
    results = []
    for index, score in ranked:
        overlap = profile.ravel() * matrix[index].toarray().ravel()
        shared = [str(terms[i]) for i in np.argsort(-overlap, kind="stable") if overlap[i] > 0][:3]
        movie = movies[index]
        results.append({key: movie[key] for key in ("title", "year", "rating", "genres")}
                       | {"match_pct": round(float(score) * 100, 1), "shared_themes": shared})
    return {"error": None, "results": results}
