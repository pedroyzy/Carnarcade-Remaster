"""Letras em pixel art, só maiúsculas, como nos fliperamas."""
import unicodedata

import pygame

from config import BRANCO, ESCURO

# Cada letra tem 5 colunas; cada número diz quais dos 7 pontos da coluna acendem
_DESENHOS = {
    "!": "00005F0000", "%": "2313086462", "'": "0000070000", "(": "001C224100",
    ")": "0041221C00", "+": "08083E0808", ",": "0080703000", "-": "0808080808",
    ".": "0000606000", "/": "2010080402", ":": "0000363600", "?": "0201590906",
    "0": "3E5149453E", "1": "00427F4000", "2": "7249494946", "3": "2141494D33",
    "4": "1814127F10", "5": "2745454539", "6": "3C4A494931", "7": "4121110907",
    "8": "3649494936", "9": "464949291E", "A": "7C1211127C", "B": "7F49494936",
    "C": "3E41414122", "D": "7F4141413E", "E": "7F49494941", "F": "7F09090901",
    "G": "3E41415173", "H": "7F0808087F", "I": "00417F4100", "J": "2040413F01",
    "K": "7F08142241", "L": "7F40404040", "M": "7F021C027F", "N": "7F0408107F",
    "O": "3E4141413E", "P": "7F09090906", "Q": "3E4151215E", "R": "7F09192946",
    "S": "2649494932", "T": "01017F0101", "U": "3F4040403F", "V": "1F2040201F",
    "W": "3F4038403F", "X": "6314081463", "Y": "0304780403", "Z": "6159494D43",
    ">": "0041221408", "<": "0814224100",
}
# acentos: pontos (x, y) em volta da letra; y negativo fica acima dela
_ACENTOS = {
    "\u0301": ((3, -3), (2, -2)), "\u0300": ((1, -3), (2, -2)),
    "\u0302": ((2, -3), (1, -2), (3, -2)),
    "\u0303": ((1, -3), (3, -3), (4, -3), (0, -2), (2, -2)),
    "\u0327": ((2, 7), (2, 8)),
}
_prontos = {}


def criar_texto(frase, escala=1, cor=BRANCO, contorno=ESCURO):
    chave = (frase, escala, cor, contorno)
    if chave in _prontos:
        return _prontos[chave]
    letras = unicodedata.normalize("NFD", frase.upper())
    tamanho = sum(1 for c in letras if not unicodedata.combining(c))
    molde = pygame.Surface((max(1, tamanho * 6 + 1), 14), pygame.SRCALPHA)
    x = -5
    for letra in letras:
        if unicodedata.combining(letra):
            pontos = _ACENTOS.get(letra, ())
        else:
            x += 6
            desenho = bytes.fromhex(_DESENHOS.get(letra, "0000000000"))
            pontos = [(i, j) for i in range(5) for j in range(8) if desenho[i] >> j & 1]
        for i, j in pontos:
            molde.set_at((x + i, 4 + j), cor)
    imagem = pygame.Surface(molde.get_size(), pygame.SRCALPHA)
    if contorno:
        borda = pygame.mask.from_surface(molde).to_surface(setcolor=contorno,
                                                          unsetcolor=(0, 0, 0, 0))
        for passo in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1)):
            imagem.blit(borda, passo)
    imagem.blit(molde, (0, 0))
    if escala > 1:
        largura, altura = imagem.get_size()
        imagem = pygame.transform.scale(imagem, (largura * escala, altura * escala))
    if len(_prontos) > 400:
        _prontos.clear()
    _prontos[chave] = imagem
    return imagem


def escrever(tela, frase, posicao, escala=1, cor=BRANCO, alinhar="centro", contorno=ESCURO):
    """alinhar pode ser 'centro', 'esquerda' ou 'direita'. O y é sempre o meio da letra."""
    imagem = criar_texto(frase, escala, cor, contorno)
    x, y = posicao
    if alinhar == "centro":
        x -= imagem.get_width() // 2
    elif alinhar == "direita":
        x -= imagem.get_width()
    tela.blit(imagem, (x, y - 7 * escala))
