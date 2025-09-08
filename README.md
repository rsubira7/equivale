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
