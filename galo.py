"""O Galo da Madrugada, montado com uma peça por fase."""
import pygame

from imagens import abrir, cortar

# A ordem em que as peças são ganhas
PECAS = ["base", "corpo", "asa_esquerda", "asa_direita", "cabeca", "acessorio"]
NOMES = {"base": "a base", "corpo": "o corpo", "asa_esquerda": "a asa esquerda",
         "asa_direita": "a asa direita", "cabeca": "a cabeça",
         "acessorio": "a coroa e o colar"}
# A ordem de desenhar: as asas ficam atrás do corpo
CAMADAS = ["asa_esquerda", "asa_direita", "base", "corpo", "cabeca", "acessorio"]
TAMANHO = (160, 170)


def imagem_da_peca(peca):
    return abrir("galo_" + peca)


def miniatura(peca, lado):
    imagem = imagem_da_peca(peca)
    imagem = imagem.subsurface(imagem.get_bounding_rect())
    escala = lado / max(imagem.get_size())
    return pygame.transform.scale(imagem, (max(1, round(imagem.get_width() * escala)),
                                           max(1, round(imagem.get_height() * escala))))


def sombra(peca, cor=(128, 112, 184), forca=120):
    mascara = pygame.mask.from_surface(imagem_da_peca(peca))
    return mascara.to_surface(setcolor=(*cor, forca), unsetcolor=(0, 0, 0, 0))


def desenhar(tela, x, y, quantas, caindo=0, balanco=0, com_sombra=True):
    """Desenha as 'quantas' primeiras peças; as que faltam viram sombra.

    'caindo' é a altura de onde a última peça ainda está descendo, e
    'balanco' faz o Galo pronto mexer as asas e a cabeça no ritmo.
    """
    ganhas = PECAS[:quantas]
    for peca in CAMADAS:
        if com_sombra and peca not in ganhas:
            tela.blit(_sombra_pronta(peca), (x, y))
    for peca in CAMADAS:
        if peca in ganhas:
            dy, imagem = 0, imagem_da_peca(peca)
            if balanco and peca.startswith("asa"):          # bate as asas
                imagem = cortar(f"galo_{peca}_bate", TAMANHO[0])[0][max(0, min(4, round(2 + balanco * 2 / 3)))]
            elif balanco and peca == "cabeca":              # e canta quando levanta a cabeça
                imagem = cortar("galo_cabeca_canta", TAMANHO[0])[0][max(0, min(2, balanco))]
                dy = -balanco
            elif peca == "acessorio":
                dy = -balanco
            if peca == ganhas[-1]:
                dy -= caindo
            tela.blit(imagem, (x, y + dy))


_sombras = {}


def _sombra_pronta(peca):
    if peca not in _sombras:
        _sombras[peca] = sombra(peca)
    return _sombras[peca]
