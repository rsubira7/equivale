from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import os, random
from typing import Literal, List, Dict, Optional
from scoring.music import norm, score_music
from scoring.movies import score_movie


app = FastAPI(title="Equivale API", version="0.1.0")

# # CORS: permita o front local (http.server) e Vite (5173) se você usar depois
# origins = [
#     "http://localhost:5500",
#     "http://127.0.0.1:5500",
#     "http://localhost:5173",
#     "http://127.0.0.1:5173",
# ]
# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=origins,
#     allow_credentials=False,
#     allow_methods=["*"],
#     allow_headers=["*"],
# )

# CORS: origens de DEV + produção (via env FRONT_ORIGINS, string separada por vírgulas)
default_dev = "http://localhost:5500,http://127.0.0.1:5500"
front_origins = os.getenv("FRONT_ORIGINS", default_dev)
origins = [o.strip() for o in front_origins.split(",") if o.strip()]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------- Dataset didático (música) ----------
SONGS = [
    {"id": 1, "title": "Sextou com S de Saudade", "artist": "Luan Santana", "genre": "sertanejo",      "year": 2019, "popularity": 85},
    {"id": 2, "title": "Lençol Dobrado",           "artist": "João Gustavo & Murilo", "genre": "sertanejo",      "year": 2019, "popularity": 82},
    {"id": 3, "title": "Evidências",               "artist": "Chitãozinho & Xororó",  "genre": "sertanejo",      "year": 1990, "popularity": 90},
    {"id": 4, "title": "Cheirosa",                 "artist": "Jorge & Mateus",        "genre": "sertanejo",      "year": 2020, "popularity": 80},
    {"id": 5, "title": "Ai Se Eu Te Pego",         "artist": "Michel Teló",            "genre": "sertanejo/pop",  "year": 2011, "popularity": 95},
    {"id": 6, "title": "Tá Rocheda",               "artist": "Os Barões da Pisadinha", "genre": "piseiro",        "year": 2020, "popularity": 88},
]

def find_song_by_title(title: str):
    n = norm(title)
    for s in SONGS:
        if norm(s["title"]) == n:
            return s
    return None

def find_song_by_id(song_id: int):
    return next((s for s in SONGS if s["id"] == song_id), None)

# ---------- Dataset didático (filme) ----------
MOVIES = [
    {"id": 101, "title": "Cidade de Deus",           "director": "Fernando Meirelles",      "genre": "crime/drama",        "year": 2002, "popularity": 95},
    {"id": 102, "title": "Tropa de Elite",           "director": "José Padilha",            "genre": "crime/action",       "year": 2007, "popularity": 90},
    {"id": 103, "title": "Central do Brasil",        "director": "Walter Salles",           "genre": "drama",              "year": 1998, "popularity": 88},
    {"id": 104, "title": "Bacurau",                  "director": "Kleber Mendonça Filho",   "genre": "thriller/drama",     "year": 2019, "popularity": 85},
    {"id": 105, "title": "O Auto da Compadecida",    "director": "Guel Arraes",             "genre": "comedy/adventure",   "year": 2000, "popularity": 89},
    {"id": 106, "title": "Tropa de Elite 2",         "director": "José Padilha",            "genre": "crime/action",       "year": 2010, "popularity": 88},
]

def find_movie_by_title(title: str):
    n = norm(title)
    for m in MOVIES:
        if norm(m["title"]) == n:
            return m
    return None

def find_movie_by_id(movie_id: int):
    return next((m for m in MOVIES if m["id"] == movie_id), None)


# ---------- Schemas ----------
class RoundRequest(BaseModel):
    category: Literal["music", "movie"]
    seed: Optional[int] = None  # opcional; se não vier, sorteio aleatório

class RoundTarget(BaseModel):
    id: int
    title: str

class RoundResponse(BaseModel):
    category: str
    target: RoundTarget

class ScoreRequest(BaseModel):
    category: Literal["music", "movie"]
    target_id: int
    guess_title: str

class ScoreResponse(BaseModel):
    score: int
    breakdown: Dict[str, int]
    guess: Dict[str, str]  # echo resumido para UI

# ---------- Endpoints ----------
@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/options")
def options(category: Literal["music", "movie"]):
    if category == "music":
        return [s["title"] for s in SONGS]
    elif category == "movie":
        return [m["title"] for m in MOVIES]

    # if category != "music":
    #     raise HTTPException(400, "Category not implemented yet.")
    # return [s["title"] for s in SONGS]

from secrets import choice as secret_choice  # aleatório cripto-safe p/ fallback

@app.post("/round", response_model=RoundResponse)
def round_(body: RoundRequest):
    if body.category == "music":
        items = SONGS
    elif body.category == "movie":
        items = MOVIES
    else:
        raise HTTPException(400, "Category not implemented.")

    # Se seed vier, usamos um Random determinístico (bom para replays/tests).
    if body.seed is not None:
        rng = random.Random(body.seed)
        t = rng.choice(items)
    else:
        t = secret_choice(items)

    return {"category": body.category, "target": {"id": t["id"], "title": t["title"]}}

# def round_(body: RoundRequest):
#     if body.category == "music":
#         t = find_song_by_id(1)
#     elif body.category == "movie":
#         t = find_movie_by_id(101)
#     else:
#         raise HTTPException(400, "Category not implemented.")
#     return {"category": body.category, "target": {"id": t["id"], "title": t["title"]}}

#     # Deteminístico por enquanto: sempre o id 1
#    target = find_song_by_id(1)
#     return {"category": body.category, "target": {"id": target["id"], "title": target["title"]}}

@app.post("/score", response_model=ScoreResponse)
def score(body: ScoreRequest):
    if body.category == "music":
        target = find_song_by_id(body.target_id)
        guess = find_song_by_title(body.guess_title)
        if not guess:
            raise HTTPException(400, detail={"message": "Guess not found", "options": [s["title"] for s in SONGS]})
        result = score_music(target, guess)
        echo = {"title": guess["title"], "artist": guess["artist"], "year": str(guess["year"]), "genre": guess["genre"], "popularity": str(guess["popularity"])}
    elif body.category == "movie":
        target = find_movie_by_id(body.target_id)
        guess = find_movie_by_title(body.guess_title)
        if not guess:
            raise HTTPException(400, detail={"message": "Guess not found", "options": [m["title"] for m in MOVIES]})
        result = score_movie(target, guess)
        echo = {"title": guess["title"], "artist": guess["director"], "year": str(guess["year"]), "genre": guess["genre"], "popularity": str(guess["popularity"])}
    else:
        raise HTTPException(400, "Category not implemented.")

    return {"score": result["score"], "breakdown": result["breakdown"], "guess": echo}

    # if body.category != "music":
    #     raise HTTPException(400, "Category not implemented yet.")
    # target = find_song_by_id(body.target_id)
    # if not target:
    #     raise HTTPException(400, f"Target not found: {body.target_id}")

    # guess = find_song_by_title(body.guess_title)
    # if not guess:
    #     suggestions = [s["title"] for s in SONGS]
    #     raise HTTPException(400, detail={"message": f"Guess not found: {body.guess_title}", "options": suggestions})

    result = score_music(target, guess)
    return {
        "score": result["score"],
        "breakdown": result["breakdown"],
        "guess": {
            "title": guess["title"],
            "artist": guess["artist"],
            "year": str(guess["year"]),
            "genre": guess["genre"],
            "popularity": str(guess["popularity"]),
        },
    }
