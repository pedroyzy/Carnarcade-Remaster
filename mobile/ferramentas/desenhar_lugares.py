"""Desenha o que é próprio de cada ponto turístico. Cada lugar tem seu programa em ferramentas/lugares/.

Uso:  python ferramentas/desenhar_lugares.py            (todos)
      python ferramentas/desenhar_lugares.py shopping   (só um)

O que o programa de cada lugar pode ter, e o arquivo que sai em assets/sprites/:
  fundo()         1280 x 200  fundo_<lugar>.png         a paisagem de perto, que se repete
  luzes_fundo()   1280 x 200  luzes_fundo_<lugar>.png   só o que acende à noite, no mesmo lugar do fundo
  longe()          960 x até 180  longe_<lugar>.png     a paisagem lá atrás, que anda mais devagar
  luzes_longe()    do tamanho de longe()                o que acende lá atrás
  piso()          lista de blocos 16 x 46               os inteiros, em ordem, e por último a ponta quebrada
  enfeites()      lista de 1 a 5 desenhos               objetos marcantes (letra M nos mapas)
  poste()         28 x 112  poste_<lugar>.png           só se o poste do lugar for diferente
  grade()         32 x 22   e pilar()  26 x 24          só na ponte
"""
import importlib
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from desenhar_sprites import salvar

LUGARES = ["shopping", "marco_zero", "bom_jesus", "fafire", "arena", "ponte"]
TAMANHOS = {"fundo": (1280, 200), "luzes_fundo": (1280, 200), "poste": (28, 112),
            "grade": (32, 22), "pilar": (26, 24)}


def desenhar(lugar):
    programa = importlib.import_module("lugares." + lugar)
    for parte in ("fundo", "luzes_fundo", "longe", "luzes_longe", "poste", "grade", "pilar"):
        if hasattr(programa, parte):
            imagem = getattr(programa, parte)()
            if parte in TAMANHOS:
                assert imagem.get_size() == TAMANHOS[parte], (lugar, parte, imagem.get_size())
            salvar(parte if parte in ("grade", "pilar") else parte + "_" + lugar, [imagem])
    blocos = programa.piso()
    assert len(blocos) > 1 and all(b.get_size() == (16, 46) for b in blocos), (lugar, "piso")
    salvar("piso_" + lugar, blocos)
    for i, enfeite in enumerate(programa.enfeites(), 1):
        salvar("enfeite_" + lugar + (f"_{i}" if i > 1 else ""), [enfeite])
    print("Pronto:", lugar)


if __name__ == "__main__":
    for nome in sys.argv[1:] or LUGARES:
        desenhar(nome)