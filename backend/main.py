from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Literal, List, Dict
import unicodedata
import math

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

def norm(s: str) -> str:
    return unicodedata.normalize("NFD", s or "").encode("ascii", "ignore").decode("ascii").strip().lower()

def find_song_by_title(title: str):
    n = norm(title)
    for s in SONGS:
        if norm(s["title"]) == n:
            return s
    return None

def find_song_by_id(song_id: int):
    return next((s for s in SONGS if s["id"] == song_id), None)

def score_music(target: Dict, guess: Dict) -> Dict:
    """Retorna {'score': int, 'breakdown': {...}} com pesos:
       genero(40) + ano(30) + popularidade(20) + artista(10)
    """
    breakdown = {"genre": 0, "year": 0, "popularity": 0, "artist": 0}

    # gênero
    if norm(target["genre"]) == norm(guess["genre"]):
        breakdown["genre"] = 40
    else:
        tg, gg = norm(target["genre"]), norm(guess["genre"])
        if tg in gg or gg in tg:
            breakdown["genre"] = 25

    # ano (−3 por ano de distância; mínimo 0)
    year_diff = abs(target["year"] - guess["year"])
    breakdown["year"] = max(0, 30 - year_diff * 3)

    # popularidade (−0.5 por ponto de distância; mínimo 0)
    pop_diff = abs(target["popularity"] - guess["popularity"])
    breakdown["popularity"] = max(0, 20 - pop_diff * 0.5)

    # mesmo artista
    if norm(target["artist"]) == norm(guess["artist"]):
        breakdown["artist"] = 10

    # >>> ajuste crítico: garantir ints nos componentes
    breakdown = {k: int(round(v)) for k, v in breakdown.items()}

    total = int(round(sum(breakdown.values())))
    return {"score": total, "breakdown": breakdown}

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
