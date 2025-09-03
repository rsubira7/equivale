from typing import Dict, Set
import unicodedata

WEIGHTS = {"genre": 40, "year": 30, "popularity": 20, "director": 10}

def norm(s: str) -> str:
    return unicodedata.normalize("NFD", s or "").encode("ascii", "ignore").decode("ascii").strip().lower()

def _genre_tokens(g: str) -> Set[str]:
    # separa por / , & espaço
    import re
    toks = re.split(r"[\/,&\s]+", norm(g))
    return {t for t in toks if t}

def compare_genre(tg: str, gg: str) -> float:
    """40 se conjuntos de gêneros iguais; 25 se houver interseção; 0 caso contrário."""
    T, G = _genre_tokens(tg), _genre_tokens(gg)
    if T == G and T:
        return 40.0
    if T & G:
        return 25.0
    return 0.0

def compare_year(ty: int, gy: int) -> float:
    # 30 se igual; -3 por ano de distância (mesma lógica de música)
    return float(max(0, 30 - abs(int(ty) - int(gy)) * 3))

def compare_popularity(tp: int, gp: int) -> float:
    # 20 se igual; -0.5 por ponto de dist, mínimo 0
    return float(max(0, 20 - abs(int(tp) - int(gp)) * 0.5))

def compare_director(td: str, gd: str) -> float:
    return 10.0 if norm(td) == norm(gd) else 0.0

def score_movie(target: Dict, guess: Dict, weights: Dict[str, int] = WEIGHTS) -> Dict:
    g = compare_genre(target["genre"], guess["genre"])
    y = compare_year(target["year"], guess["year"])
    p = compare_popularity(target["popularity"], guess["popularity"])
    d = compare_director(target["director"], guess["director"])
    breakdown = {"genre": int(round(g)), "year": int(round(y)), "popularity": int(round(p)), "director": int(round(d))}
    return {"score": int(round(sum(breakdown.values()))), "breakdown": breakdown}