from scoring.movies import score_movie, WEIGHTS

CIDADE = {"id":101,"title":"Cidade de Deus","director":"Fernando Meirelles","genre":"crime/drama","year":2002,"popularity":95}
TROPA1  = {"id":102,"title":"Tropa de Elite","director":"José Padilha","genre":"crime/action","year":2007,"popularity":90}
CENTRAL = {"id":103,"title":"Central do Brasil","director":"Walter Salles","genre":"drama","year":1998,"popularity":88}
TROPA2  = {"id":106,"title":"Tropa de Elite 2","director":"José Padilha","genre":"crime/action","year":2010,"popularity":88}

def test_tropa1_vs_cidade():
    r = score_movie(CIDADE, TROPA1, WEIGHTS)
    # genero 25 (interseção 'crime'), ano 15 (dif 5), pop ~18, diretor 0 => ~58
    assert r["score"] == 58

def test_central_vs_cidade():
    r = score_movie(CIDADE, CENTRAL, WEIGHTS)
    # genero 25 ('drama' intersect), ano 18 (dif 4), pop ~17 => ~60
    assert r["score"] == 59

def test_tropa2_vs_cidade():
    r = score_movie(CIDADE, TROPA2, WEIGHTS)
    # genero 25, ano 6 (dif 8), pop ~17 => ~48
    assert r["score"] == 47
