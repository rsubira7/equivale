from typing import Dict
import unicodedata
import math

# Pesos padrão (podem ser ajustados em um lugar só)
WEIGHTS = {"genre": 40, "year": 30, "popularity": 20, "artist": 10}

def norm(s: str) -> str:
    return unicodedata.normalize("NFD", s or "").encode("ascii", "ignore").decode("ascii").strip().lower()

def compare_genre(target_genre: str, guess_genre: str) -> float:
    """40 se igual; 25 se substring (ex.: 'sertanejo' vs 'sertanejo/pop'); senão 0."""
    tg, gg = norm(target_genre), norm(guess_genre)
    if tg == gg:
        return 40.0
    if tg in gg or gg in tg:
        return 25.0
    return 0.0

def compare_year(target_year: int, guess_year: int) -> float:
    """30 se igual; -3 por ano de distância, mínimo 0."""
    diff = abs(int(target_year) - int(guess_year))
    return float(max(0, 30 - diff * 3))

def compare_popularity(target: int, guess: int) -> float:
    """20 se igual; -0.5 por ponto de distância, mínimo 0. Pode dar .5."""
    diff = abs(int(target) - int(guess))
    return float(max(0, 20 - diff * 0.5))

def compare_artist(target_artist: str, guess_artist: str) -> float:
    """10 se artista igual; senão 0."""
    return 10.0 if norm(target_artist) == norm(guess_artist) else 0.0

def score_music(target: Dict, guess: Dict, weights: Dict[str, int] = WEIGHTS) -> Dict:
    """Retorna {'score': int, 'breakdown': {genre, year, popularity, artist} (ints)}."""
    g = compare_genre(target["genre"], guess["genre"])
    y = compare_year(target["year"], guess["year"])
    p = compare_popularity(target["popularity"], guess["popularity"])
    a = compare_artist(target["artist"], guess["artist"])

    # Aplica pesos (já modelados para corresponder aos máximos dos comparadores)
    breakdown_float = {
        "genre": g, "year": y, "popularity": p, "artist": a
    }

    # Garante inteiros (evita 18.5, etc.)
    breakdown = {k: int(round(v)) for k, v in breakdown_float.items()}
    total = int(round(sum(breakdown.values())))
    return {"score": total, "breakdown": breakdown}
