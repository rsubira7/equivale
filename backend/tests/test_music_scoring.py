from scoring.music import score_music, WEIGHTS

# Mini dataset réplica (igual ao do main.py)
SEXTOU = {"id": 1, "title": "Sextou com S de Saudade", "artist": "Luan Santana", "genre": "sertanejo",     "year": 2019, "popularity": 85}
LENÇOL  = {"id": 2, "title": "Lençol Dobrado",           "artist": "João Gustavo & Murilo", "genre": "sertanejo",     "year": 2019, "popularity": 82}
EVID    = {"id": 3, "title": "Evidências",               "artist": "Chitãozinho & Xororó",  "genre": "sertanejo",     "year": 1990, "popularity": 90}
ROCHEDA = {"id": 6, "title": "Tá Rocheda",               "artist": "Os Barões da Pisadinha", "genre": "piseiro",       "year": 2020, "popularity": 88}

def test_lençol_perto_de_sextou():
    r = score_music(SEXTOU, LENÇOL, WEIGHTS)
    assert r["score"] == 88  # gênero 40 + ano 30 + pop ~18.5->18 + artista 0

def test_evidencias_distante_no_ano():
    r = score_music(SEXTOU, EVID, WEIGHTS)
    assert r["score"] == 58  # gênero 40 + ano 0 + pop ~17.5->18 + artista 0

def test_ta_rocheda_genero_diferente():
    r = score_music(SEXTOU, ROCHEDA, WEIGHTS)
    assert r["score"] == 45  # gênero 0 + ano 27 + pop 18 + artista 0

def test_breakdown_soma_score_e_faixa_valida():
    r = score_music(SEXTOU, LENÇOL, WEIGHTS)
    b = r["breakdown"]
    assert r["score"] == sum(b.values())
    assert 0 <= r["score"] <= 100
    # todos inteiros
    assert all(isinstance(v, int) for v in b.values())
