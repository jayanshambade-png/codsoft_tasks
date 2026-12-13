from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))

import streamlit as st
from recommender import load_catalog, recommend_movies

st.set_page_config(page_title="CineMatch", page_icon="🎬", layout="wide")
st.html('<style>[data-testid="stCaptionContainer"] { opacity: 1; }</style>')
st.title("CineMatch")
st.write("Discover your next film through the stories you already enjoy.")
movies, _, _ = load_catalog()

with st.container(border=True):
    selected = st.multiselect("Select movies you enjoyed", options=[movie["title"] for movie in movies],
                             default=["Inception", "Interstellar"])
    decades, rating = st.columns([2, 1])
    decade = decades.pills("Decade", ["All", "1990s", "2000s", "2010s", "2020s"], default="All")
    minimum = rating.slider("Minimum Rating", 5.0, 9.5, 7.5, 0.1)

result = recommend_movies(selected, minimum, decade or "All")
if result["error"]:
    st.info(result["error"])
elif not result["results"]:
    st.info("No films meet these filters. Try another decade or lower the minimum rating.")
else:
    st.subheader("Recommended for you")
    recommendations = result["results"]
    for offset in range(0, len(recommendations), 2):
        columns = st.columns(2, gap="medium")
        for column, movie in zip(columns, recommendations[offset:offset + 2]):
            with column, st.container(border=True):
                st.subheader(f"{movie['title']} ({movie['year']})")
                st.badge(f"⭐ {movie['rating']:.1f}", color="orange")
                st.markdown(" ".join(f"`{genre}`" for genre in movie["genres"]))
                match_pct = movie["match_pct"]
                st.progress(match_pct / 100, text=f"{match_pct}% Match")
                st.write("Shared themes: " + (", ".join(movie["shared_themes"]) or "No shared terms"))
