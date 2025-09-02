from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Literal, List, Dict
from scoring.music import norm, score_music  # <-- novo

app = FastAPI(title="Equivale API", version="0.1.0")

# CORS: permita o front local (http.server) e Vite (5173) se você usar depois
origins = [
    "http://localhost:5500",
    "http://127.0.0.1:5500",
    "http://localhost:5173",
    "http://127.0.0.1:5173",
]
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

# ---------- Schemas ----------
class RoundRequest(BaseModel):
    category: Literal["music"]

class RoundTarget(BaseModel):
    id: int
    title: str

class RoundResponse(BaseModel):
    category: str
    target: RoundTarget

class ScoreRequest(BaseModel):
    category: Literal["music"]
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
def options(category: Literal["music"]):
    if category != "music":
        raise HTTPException(400, "Category not implemented yet.")
    return [s["title"] for s in SONGS]

@app.post("/round", response_model=RoundResponse)
def round_(body: RoundRequest):
    # Deteminístico por enquanto: sempre o id 1
    target = find_song_by_id(1)
    return {"category": body.category, "target": {"id": target["id"], "title": target["title"]}}

@app.post("/score", response_model=ScoreResponse)
def score(body: ScoreRequest):
    if body.category != "music":
        raise HTTPException(400, "Category not implemented yet.")
    target = find_song_by_id(body.target_id)
    if not target:
        raise HTTPException(400, f"Target not found: {body.target_id}")

    guess = find_song_by_title(body.guess_title)
    if not guess:
        suggestions = [s["title"] for s in SONGS]
        raise HTTPException(400, detail={"message": f"Guess not found: {body.guess_title}", "options": suggestions})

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
