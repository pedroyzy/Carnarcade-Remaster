"""O cenário: céu que muda de hora, prédios, rio, bandeirinhas, postes e chão."""
import math
import random

import pygame

from config import ALTURA, BLOCO, CHAO, LARGURA
from imagens import abrir, cortar, existe, misturar

# Cores de cada hora: 0 tarde, 1 pôr do sol, 2 noite, 3 amanhecer
HORAS = [
    {"alto": (74, 156, 232), "baixo": (255, 228, 164), "luz": (255, 255, 255),
     "agua": (58, 138, 190), "longe": (146, 158, 204), "perto": (104, 110, 166)},
    {"alto": (112, 74, 168), "baixo": (255, 152, 84), "luz": (255, 220, 196),
     "agua": (152, 92, 138), "longe": (158, 92, 142), "perto": (96, 60, 118)},
    {"alto": (14, 14, 48), "baixo": (70, 52, 128), "luz": (166, 160, 220),
     "agua": (30, 40, 96), "longe": (46, 42, 96), "perto": (30, 28, 70)},
    {"alto": (92, 112, 200), "baixo": (255, 196, 156), "luz": (255, 234, 226),
     "agua": (126, 130, 184), "longe": (156, 124, 176), "perto": (108, 86, 146)},
]
# O que cada lugar tem: silhueta do centro, água atrás, guarda-corpo, trio elétrico
LUGARES = {
    "shopping": {"centro": True, "agua": False, "grade": False, "trio": False},
    "marco_zero": {"centro": False, "agua": True, "grade": False, "trio": False},
    "bom_jesus": {"centro": False, "agua": False, "grade": False, "trio": False},
    "fafire": {"centro": True, "agua": False, "grade": False, "trio": False},
    "arena": {"centro": False, "agua": False, "grade": False, "trio": False},
    "ponte": {"centro": True, "agua": True, "grade": True, "trio": True},
}
HORIZONTE = 172     # onde a água encontra a outra margem
PEDACO = 160        # a largura das paisagens tem de ser múltipla disto


def cores_da_hora(hora):
    antes = min(2, int(hora))
    return {nome: misturar(cor, HORAS[antes + 1][nome], hora - antes)
            for nome, cor in HORAS[antes].items()}


class Cenario:
    def __init__(self, lugar, largura):
        self.lugar = lugar
        self.tem = LUGARES[lugar]
        self.largura = largura      # tamanho da fase, em pontos
        self.tempo = 0
        self.passo_da_hora = None
        self.tingidas = {}
        self.pedacos = {}
        self.renovou = False
        sorteio = random.Random(9)
        self.estrelas = [(sorteio.randrange(LARGURA), sorteio.randrange(120), sorteio.randrange(60))
                         for _ in range(70)]
        self.brilho = self.criar_brilho()
        # desenhos que nem todo lugar tem
        self.longe = "longe_" + lugar if existe("longe_" + lugar) else None
        self.poste = "poste_" + lugar if existe("poste_" + lugar) else "poste"
        self.pisos = abrir("piso_" + lugar).get_width() // 16 - 1       # o último quadro é a ponta

    @staticmethod
    def criar_brilho():
        """Luz redonda dos postes, somada por cima do desenho."""
        luz = pygame.Surface((90, 90))
        for raio, forca in ((38, 9), (28, 18), (19, 30), (11, 50)):
            pygame.draw.circle(luz, (forca, int(forca * .8), int(forca * .45)), (45, 45), raio)
        return luz

    def mudar_hora(self, hora):
        """Recalcula as cores só quando a hora anda um pouquinho."""
        passo = round(hora * 25)
        if passo == self.passo_da_hora:
            return
        self.passo_da_hora = passo
        self.hora = passo / 25
        self.cores = cores_da_hora(self.hora)
        self.noite = max(0, 1 - abs(self.hora - 2))     # 1 no meio da noite
        self.tingidas = {}
        self.ceu = pygame.Surface((LARGURA, ALTURA))
        for y in range(0, ALTURA, 6):                   # faixas, como nos jogos de 8 bits
            t = min(1, y / HORIZONTE)
            self.ceu.fill(misturar(self.cores["alto"], self.cores["baixo"], t), (0, y, LARGURA, 6))

    def tingir(self, nome, largura=None, quadro=0):
        """Imagem com a luz da hora. Guarda pronta até a hora mudar."""
        chave = (nome, quadro)
        if chave not in self.tingidas:
            imagem = (cortar(nome, largura)[0][quadro] if largura else abrir(nome)).copy()
            imagem.fill(self.cores["luz"], special_flags=pygame.BLEND_RGB_MULT)
            self.tingidas[chave] = imagem
        return self.tingidas[chave]

    def forca_das_luzes(self):
        """Janelas e letreiros: acendem no pôr do sol e quase somem quando amanhece."""
        if self.hora < 2.5:
            return max(0, min(1, (self.hora - 0.4) / 0.7))
        return 1 - 0.7 * min(1, (self.hora - 2.5) / 0.5)

    def pedaco(self, nome, i):
        """Um pedaço da paisagem com a luz da hora e, por cima, o que acende à noite (luzes_<nome>).

        Pintar a paisagem toda de uma vez dava uma travadinha: por quadro, só um pedaço se renova.
        """
        passo, imagem = self.pedacos.get((nome, i), (None, None))
        if passo == self.passo_da_hora:
            return imagem
        if imagem and self.renovou and abs(passo - self.passo_da_hora) <= 2:
            return imagem
        area = (i * PEDACO, 0, PEDACO, abrir(nome).get_height())
        imagem = abrir(nome).subsurface(area).copy()
        imagem.fill(self.cores["luz"], special_flags=pygame.BLEND_RGB_MULT)
        forca = self.forca_das_luzes()
        if forca > 0 and existe("luzes_" + nome):
            luzes = abrir("luzes_" + nome).subsurface(area).copy()
            luzes.fill((255, 255, 255, int(255 * forca)), special_flags=pygame.BLEND_RGBA_MULT)
            imagem.blit(luzes, (0, 0))
        self.pedacos[nome, i] = self.passo_da_hora, imagem
        self.renovou = True
        return imagem

    def desenhar_paisagem(self, tela, nome, base, deslocamento):
        largura, altura = abrir(nome).get_size()
        comeco = int(deslocamento) % largura
        for p in range(comeco // PEDACO, (comeco + LARGURA - 1) // PEDACO + 1):
            tela.blit(self.pedaco(nome, p % (largura // PEDACO)), (p * PEDACO - comeco, base - altura))
    def silhueta(self, nome, cor):
        chave = ("silhueta", nome)
        if chave not in self.tingidas:
            imagem = abrir(nome).copy()
            imagem.fill(cor, special_flags=pygame.BLEND_RGB_MULT)
            if self.noite > 0.15 or self.hora > 0.8:
                janelas = abrir(nome.replace("predios", "janelas")).copy()
                janelas.set_alpha(int(255 * min(1, 0.35 + self.noite)))
                imagem.blit(janelas, (0, 0))
            self.tingidas[chave] = imagem
        return self.tingidas[chave]

    def repetir(self, tela, imagem, y, deslocamento):
        largura = imagem.get_width()
        x = -(int(deslocamento) % largura)
        while x < LARGURA:
            tela.blit(imagem, (x, y))
            x += largura

    # ------------------------------------------------------------ fundo
    def desenhar_fundo(self, tela, camera, hora):
        self.tempo += 1
        self.renovou = False
        self.mudar_hora(hora)
        tela.blit(self.ceu, (0, 0))
        self.desenhar_astros(tela, camera)
        if self.longe:
            base = HORIZONTE if self.tem["agua"] else CHAO
            self.desenhar_paisagem(tela, self.longe, base + 2, camera * 0.15)
        elif self.tem["centro"]:
            base = HORIZONTE if self.tem["agua"] else CHAO - 60
            self.repetir(tela, self.silhueta("predios_longe", self.cores["longe"]),
                         base - 108, camera * 0.12)
            if self.lugar == "ponte":
                self.repetir(tela, self.silhueta("predios_perto", self.cores["perto"]),
                             base - 68, camera * 0.22)
        if self.tem["agua"]:
            self.desenhar_agua(tela, HORIZONTE, CHAO, camera * 0.35)
        self.desenhar_paisagem(tela, "fundo_" + self.lugar, CHAO + 2, camera * 0.35)
        if self.tem["trio"]:
            x = (self.tempo * 0.35 - camera * 0.35) % (LARGURA + 300) - 150
            quadro = cortar("trio", 112)[0][self.tempo // 6 % 8]
            tela.blit(quadro, (int(x), HORIZONTE - 55))
        self.desenhar_postes(tela, camera)

    def desenhar_astros(self, tela, camera):
        if self.noite > 0:
            for x, y, pisca in self.estrelas:
                if (self.tempo + pisca * 7) % 240 > 12:
                    cor = misturar(self.ceu.get_at((x, y))[:3], (255, 255, 230), self.noite)
                    tela.set_at((x, y), cor)
            y = int(40 + 120 * (1 - self.noite))
            pygame.draw.circle(tela, (250, 244, 214), (376, y), 13)
            pygame.draw.circle(tela, (226, 214, 190), (372, y - 3), 3)
            pygame.draw.circle(tela, (226, 214, 190), (381, y + 5), 2)
        if self.hora < 1.4:                 # sol descendo
            centro = (360, int(56 + 90 * self.hora))
            pygame.draw.circle(tela, misturar(self.cores["baixo"], (255, 255, 255), .35), centro, 21)
            pygame.draw.circle(tela, (255, 244, 190), centro, 16)
        elif self.hora > 2.45:              # sol nascendo
            centro = (110, int(178 - 110 * (self.hora - 2.45)))
            pygame.draw.circle(tela, misturar(self.cores["baixo"], (255, 255, 255), .35), centro, 23)
            pygame.draw.circle(tela, (255, 236, 170), centro, 17)

    def desenhar_agua(self, tela, topo, fim, deslocamento):
        """Rio animado: listras claras que andam e tremem."""
        cor = self.cores["agua"]
        tela.fill(cor, (0, topo, LARGURA, fim - topo))
        clara = misturar(cor, (255, 255, 255), 0.35)
        escura = misturar(cor, (0, 0, 20), 0.25)
        for i, y in enumerate(range(topo + 2, fim, 4)):
            perto = 1 + (y - topo) / 18
            onda = 5 * math.sin(self.tempo / 28 + i * 1.7)
            passo = int(26 + 8 * perto)
            inicio = int(onda + i * 17 - deslocamento * (0.8 + perto / 8) + self.tempo * .12 * perto)
            for x in range(inicio % passo - passo, LARGURA, passo):
                pygame.draw.line(tela, clara if i % 2 else escura, (x, y), (x + int(4 + 3 * perto), y))

    def desenhar_postes(self, tela, camera):
        poste = self.tingir(self.poste)
        primeiro = int(camera // 176)
        for i in range(primeiro - 1, primeiro + 5):
            x = i * 176 + 60 - int(camera)
            self.desenhar_bandeirinhas(tela, x + 13, x + 189, CHAO - 98, i)
            tela.blit(poste, (x, CHAO - 112))
            if self.noite > 0.1 or 0.9 < self.hora < 2.8:
                for lado in (4, 22):
                    tela.blit(self.brilho, (x + lado - 45, CHAO - 148),
                              special_flags=pygame.BLEND_RGB_ADD)

    def desenhar_bandeirinhas(self, tela, x1, x2, y, semente):
        cores = [(226, 58, 66), (255, 218, 64), (74, 190, 90), (72, 138, 246), (244, 104, 176)]
        anterior = None
        for i in range(17):
            t = i / 16
            x = int(x1 + (x2 - x1) * t)
            barriga = 26 * 4 * t * (1 - t) + 1.5 * math.sin(self.tempo / 22 + i / 2)
            ponto = (x, int(y + barriga))
            if anterior:
                pygame.draw.line(tela, (60, 50, 80), anterior, ponto)
                bx, by = anterior
                balanco = round(math.sin(self.tempo / 14 + i + semente))
                pygame.draw.polygon(tela, cores[(i + semente) % 5],
                                    [(bx + 1, by + 1), (bx + 8, by + 1), (bx + 4 + balanco, by + 9)])
            anterior = ponto

    # ------------------------------------------------------------ chão
    def desenhar_chao(self, tela, camera, mapa):
        """Água embaixo, o piso por cima e as pontas quebradas na beira dos buracos."""
        fundo = self.cores["agua"] if self.tem["grade"] else misturar(self.cores["agua"], (12, 8, 24), .6)
        tela.fill(fundo, (0, CHAO, LARGURA, 22))
        self.desenhar_agua(tela, CHAO + 20, ALTURA, camera)
        nome = "piso_" + self.lugar
        ponta = self.tingir(nome, 16, self.pisos)
        coluna = int(camera // BLOCO)
        for c in range(coluna, coluna + LARGURA // BLOCO + 2):
            if not mapa.tem_chao(c):
                continue
            x = c * BLOCO - int(camera)
            if self.lugar == "ponte" and c % 12 == 5:
                tela.blit(self.tingir("pilar"), (x - 5, CHAO + 25))
            if not mapa.tem_chao(c + 1):
                tela.blit(ponta, (x, CHAO))
            elif not mapa.tem_chao(c - 1):
                tela.blit(pygame.transform.flip(ponta, True, False), (x, CHAO))
            else:
                tela.blit(self.tingir(nome, 16, c % self.pisos), (x, CHAO))
            if self.tem["grade"] and c % 2 == 0 and mapa.tem_chao(c + 1):
                tela.blit(self.tingir("grade"), (x, CHAO - 21))
