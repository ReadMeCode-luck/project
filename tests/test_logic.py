import pytest
import json
import tempfile
import os
from logic import load_movies, add_movie, mark_watched, find_by_year


def test_load_movies_empty():
    result = load_movies("non_existent_file.json")
    assert result == []

    with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
        f.write('')
        temp_file = f.name

    try:
        result = load_movies(temp_file)
        assert result == []
    finally:
        os.unlink(temp_file)

    with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
        json.dump([], f)
        temp_file = f.name

    try:
        result = load_movies(temp_file)
        assert result == []
    finally:
        os.unlink(temp_file)


def test_add_movie():
    with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
        json.dump([], f)
        temp_file = f.name

    try:
        movies = load_movies(temp_file)
        assert len(movies) == 0

        # Добавляем фильм
        new_movie = add_movie(movies, "Inception", "Christopher Nolan", 2010, "Sci-Fi")
        assert new_movie["title"] == "Inception"
        assert new_movie["director"] == "Christopher Nolan"
        assert new_movie["year"] == 2010
        assert new_movie["genre"] == "Sci-Fi"
        assert new_movie["watched"] == False
        assert new_movie["id"] == 1

        assert len(movies) == 1
        assert movies[0] == new_movie

        second_movie = add_movie(movies, "The Matrix", "Lana Wachowski", 1999, "Action")
        assert second_movie["id"] == 2
        assert len(movies) == 2
    finally:
        os.unlink(temp_file)


def test_mark_watched():
    movies = [
        {"id": 1, "title": "Film 1", "director": "Dir 1", "year": 2020, "genre": "Action", "watched": False},
        {"id": 2, "title": "Film 2", "director": "Dir 2", "year": 2021, "genre": "Comedy", "watched": False},
        {"id": 3, "title": "Film 3", "director": "Dir 3", "year": 2022, "genre": "Drama", "watched": True}
    ]

    result = mark_watched(movies, 1)
    assert result is True
    assert movies[0]["watched"] == True

    result = mark_watched(movies, 3)
    assert result is True
    assert movies[2]["watched"] == True

    result = mark_watched(movies, 999)
    assert result is False

    assert movies[1]["watched"] == False


def test_find_by_year():
    movies = [
        {"id": 1, "title": "Film 2020", "director": "Dir 1", "year": 2020, "genre": "Action", "watched": False},
        {"id": 2, "title": "Film 2021", "director": "Dir 2", "year": 2021, "genre": "Comedy", "watched": False},
        {"id": 3, "title": "Another 2020", "director": "Dir 3", "year": 2020, "genre": "Drama", "watched": True},
        {"id": 4, "title": "Film 2022", "director": "Dir 4", "year": 2022, "genre": "Sci-Fi", "watched": False}
    ]

    result_2020 = find_by_year(movies, 2020)
    assert len(result_2020) == 2
    assert all(movie["year"] == 2020 for movie in result_2020)

    titles = [movie["title"] for movie in result_2020]
    assert "Film 2020" in titles
    assert "Another 2020" in titles

    result_2021 = find_by_year(movies, 2021)
    assert len(result_2021) == 1
    assert result_2021[0]["title"] == "Film 2021"

    result_1999 = find_by_year(movies, 1999)
    assert len(result_1999) == 0

    result_2022 = find_by_year(movies, 2022)
    assert len(result_2022) == 1
    assert result_2022[0]["title"] == "Film 2022"


def test_save_and_load():
    with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
        temp_file = f.name

    try:
        test_movies = [
            {"id": 1, "title": "Test Film", "director": "Test Director",
             "year": 2023, "genre": "Test", "watched": False}
        ]

        try:
            from logic import save_movies
            save_movies(test_movies, temp_file)

            loaded_movies = load_movies(temp_file)

            assert len(loaded_movies) == 1
            assert loaded_movies[0]["title"] == "Test Film"
            assert loaded_movies[0]["director"] == "Test Director"
            assert loaded_movies[0]["year"] == 2023
        except ImportError:
            pytest.skip("Функция save_movies не найдена")
    finally:
        if os.path.exists(temp_file):
            os.unlink(temp_file)