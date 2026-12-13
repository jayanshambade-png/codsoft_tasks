from recommender import load_catalog, recommend_movies


def main():
    movies, _, _ = load_catalog()
    assert len(movies) == 60 and len({m["title"] for m in movies}) == 60
    assert all(8 <= len(m["themes"].split()) <= 12 for m in movies)
    sci_fi = recommend_movies(["Interstellar", "The Martian"])
    animation = recommend_movies(["Coco", "Inside Out"])
    assert not sci_fi["error"] and not animation["error"]
    assert sci_fi["results"][0]["title"] != animation["results"][0]["title"]
    assert not {"Interstellar", "The Martian"} & {m["title"] for m in sci_fi["results"]}
    filtered = recommend_movies(["Inception"], min_rating=8.0, decade="2020s")["results"]
    assert filtered and all(m["rating"] >= 8 and 2020 <= m["year"] < 2030 for m in filtered)
    assert recommend_movies(["Nonexistent Film"])["error"]
    assert recommend_movies([])["error"]
    assert recommend_movies(["Coco"], decade="oops")["error"]
    assert recommend_movies(["Coco"], min_rating=float("nan"))["error"]
    assert recommend_movies(["Coco"], min_rating=10)["results"] == []
    assert recommend_movies(["Coco", "Coco"]) == recommend_movies(["Coco"])
    assert all(0 <= m["match_pct"] <= 100 and len(m["shared_themes"]) <= 3 for m in sci_fi["results"])
    print("PASS recommender: 60 movies; distinct preferences; exclusions; filters; explanations; invalid inputs")
    print("Space picks: " + ", ".join(m["title"] for m in sci_fi["results"][:3]))


if __name__ == "__main__":
    main()
