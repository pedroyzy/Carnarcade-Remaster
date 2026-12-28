"""O que o jogador já conquistou: fase, pontos, moedas, armas e recorde."""
import json
import os

from config import PASTA_SALVOS
from fases import FASES

ARQUIVO = os.path.join(PASTA_SALVOS, "progresso.json")


class Partida:
    def __init__(self):
        self.recorde = 0
        self.nova()

    def nova(self):
        self.fase = 0               # em qual fase está; também é o número de peças ganhas
        self.pontos = 0
        self.moedas = 0
        self.armas = ["reciclavel"]
        self.arma = "reciclavel"
        self.no_chefe = False       # já chegou à barraca de armas

    @property
    def comecou(self):
        return self.fase > 0 or self.no_chefe

    def salvar(self):
        dados = {nome: getattr(self, nome) for nome in
                 ("fase", "pontos", "moedas", "armas", "arma", "no_chefe", "recorde")}
        try:
            with open(ARQUIVO, "w", encoding="utf-8") as arquivo:
                json.dump(dados, arquivo, indent=2)
        except OSError as erro:
            print("Não deu para salvar o progresso:", erro)

    def carregar(self):
        from armas import ARMAS
        try:
            with open(ARQUIVO, encoding="utf-8") as arquivo:
                dados = json.load(arquivo)
            self.recorde = max(0, int(dados["recorde"]))
            fase = int(dados["fase"])
            if not 0 <= fase < len(FASES):
                return
            self.fase = fase
            self.pontos, self.moedas = max(0, int(dados["pontos"])), max(0, int(dados["moedas"]))
            self.armas = [a for a in ARMAS if a in dados["armas"] or a == "reciclavel"]
            self.arma = dados["arma"] if dados["arma"] in self.armas else "reciclavel"
            self.no_chefe = bool(dados["no_chefe"]) and fase == len(FASES) - 1
        except (OSError, ValueError, TypeError, KeyError):
            pass                    # primeira vez ou arquivo estragado: começa do zero
