# Equivale

Joguinho de “equivalências” por categoria (**Música**, **Filmes**…). Receba um **alvo** e tente sugerir o item **mais equivalente** com base em atributos como **gênero**, **ano**, **popularidade** e **artista/diretor**. O score vem com **breakdown** (quanto cada critério contribuiu).

**Live**
- Frontend: https://equivale.netlify.app/
- Backend (API): https://equivale.onrender.com/

---

## Sumário
- [Stack](#stack)
- [Arquitetura & Pastas](#arquitetura--pastas)
- [Como rodar local](#como-rodar-local)
- [API (contratos)](#api-contratos)
- [Engine de Scoring](#engine-de-scoring)
- [Testes](#testes)
- [Deploy](#deploy)
- [Variáveis de ambiente](#variáveis-de-ambiente)
- [Roadmap](#roadmap)
- [Troubleshooting](#troubleshooting)
- [Contribuição & Commits](#contribuição--commits)
- [Licença](#licença)

---

## Stack
- **Frontend:** HTML + CSS + JS (estático, sem build)
- **Backend:** Python **FastAPI** + **Uvicorn**
- **Hospedagem:** Front **Netlify** | Back **Render**
- **Testes:** `pytest`

---

## Arquitetura & Pastas
equivale/
  index.html           # UI
  styles.css
  app.js               # lógica do front + integração com API
  backend/
    main.py            # FastAPI (endpoints, datasets, orquestração)
    requirements.txt
    scoring/
      __init__.py
      music.py         # engine: Música (genre/year/popularity/artist)
      movies.py        # engine: Filmes (genre/year/popularity/director)
    tests/
      test_music_scoring.py
      test_movie_scoring.py
    pytest.ini         # pythonpath=.

## Como rodar local
### Frontend
```bash
cd equivale
python3 -m http.server 5500
# abre http://127.0.0.1:5500
```
### Backend (venv recomendado):
```bash
cd equivale/backend
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -U pip
python -m pip install -r requirements.txt
python -m uvicorn main:app --reload --port 8000
# API em http://127.0.0.1:8000
```

O front detecta se está em localhost e usa http://127.0.0.1:8000. Em produção, aponta para a URL do Render (ver app.js).

## API (contratos)
### Health
```bash
GET /health -> { "status": "ok" }
```

### Opções (autocomplete)
```bash
GET /options?category=music|movie
-> ["Título A", "Título B", ...]
```

### Criar rodada (sorteio do alvo)
```bash
POST /round
{ "category": "music" | "movie", "seed": 42? }  // seed opcional p/ sorteio determinístico
-> { "category": "...", "target": { "id": 1, "title": "..." } }
```

### Score
```bash
POST /score
{ "category":"music"|"movie", "target_id": 1, "guess_title":"Lençol Dobrado" }
-> {
     "score": 88,
     "breakdown": { "genre": 40, "year": 30, "popularity": 18, "artist": 0 },
     "guess": { "title":"...", "artist|director":"...", "year":"...", "genre":"...", "popularity":"..." }
   }
```

### Exemplos de curl
```bash
curl -s "https://equivale.onrender.com/options?category=music"
curl -s -X POST "https://equivale.onrender.com/round" \
  -H "Content-Type: application/json" -d '{"category":"movie","seed":42}'
curl -s -X POST "https://equivale.onrender.com/score" \
  -H "Content-Type: application/json" \
  -d '{"category":"music","target_id":1,"guess_title":"Lençol Dobrado"}'
  ```

## Engine de Scoring
- Música: pesos genre(40) + year(30) + popularity(20) + artist(10)
- Filmes: pesos genre(40) + year(30) + popularity(20) + director(10)
- Heurísticas:
    - Gênero: exato = 40; interseção/substring = 25 (Música) | interseção de tokens (Filmes)
    - Ano: 30 − 3 × |Δ ano| (mín 0)
    - Popularidade: 20 − 0.5 × |Δ pop| (mín 0)
    - Artista/Diretor: igual = 10
- Arredondamento: componentes e total são inteiros usando round do Python (half-to-even).

Motores:
- backend/scoring/music.py → score_music(target, guess)
- backend/scoring/movies.py → score_movie(target, guess)

## Testes
Rodar a suíte:
```bash
cd equivale/backend
source .venv/bin/activate
python -m pytest -q
```

Cobertura:
- Música: 3 casos (e invariantes)
- Filmes: 3 casos (ajustados para banker’s rounding)

## Deploy
- Backend (Render)
    - Root: backend
    - Start: uvicorn main:app --host 0.0.0.0 --port $PORT
    - Env: FRONT_ORIGINS=https://equivale.netlify.app (pode incluir dev: ,...,http://localhost:5500)
- Frontend (Netlify)
    - Base: / (raiz)
    - Build: (vazio)
    - Publish: /
    - app.js usa API_URL dinâmico (dev vs prod)

Checklist pós-deploy
- /health 200 em produção
- /options, /round, /score sem erro de CORS
- Alvos sorteados variando a cada “Começar”
- Música e Filme funcionando, histórico no navegador ok

## Variáveis de ambiente
- Backend
    - FRONT_ORIGINS: lista de origens autorizadas (CSV). Ex.:
https://equivale.netlify.app,http://localhost:5500,http://127.0.0.1:5500
    - (Opcional) PYTHON_VERSION na Render
- Frontend
    - Não usa secrets. A URL do back está hard-coded como prod e alterna para localhost quando detecta ambiente local.

## Roadmap
-  Melhor UI do breakdown (barras por critério)
-  Modo “N tentativas/dica” (e.g., destacar critério mais distante)
-  Dataset externo (ex.: iTunes Search API p/ músicas; sem chave)
-  Palpites fora do dataset (back consulta API pública)
-  Leaderboard simples (por sessão / global)
-  IA (similaridade semântica leve + explicação)
-  Sorteio com “no-repeat” curto por categoria

## Troubleshooting
- Failed to fetch no front → ver DevTools/Network; geralmente CORS na produção.
- ModuleNotFoundError: scoring ao testar → rode pytest dentro de backend/ (tem pytest.ini).
- uvicorn não encontrado → ative o venv e use python -m uvicorn ....
- Arredondamento “estranho” → Python usa banker’s rounding (16.5 → 16).

## Contribuição & Commits
- Commits pequenos por intenção (Conventional Commits):
`feat:`, `fix:`, `chore:`, `refactor:`, `test:`, etc.
- Exemplos:
    - ```feat(api): alvo aleatório em /round (+seed opcional)```
    - ``feat(front): habilitar categoria Filme``
    - `test(movie): cobrir engine com 3 casos`
    - `chore(git): ignorar venv/__pycache__`