"""Compõe as músicas do Carnarcade: frevo de rua, frevo de bloco e maracatu.

Nenhuma gravação foi usada: as melodias foram escritas para este jogo e os
instrumentos (metais, sax, flauta, tuba, caixa, surdo, alfaia...) são contas.
Uso:  python ferramentas/gerar_musicas.py     (precisa do numpy)
"""
import functools

import numpy as np

from gerar_sons import TAXA, freq, salvar, somar, sorteio, tempo

# Cada compasso de frevo (2/4) tem 8 semicolcheias. "-" prolonga e "." é silêncio.
# Parte A: pergunta ligeira dos saxofones, resposta dos metais
SAX_A = """
D5 G5 F#5 G5 Bb5 - A5 G5     | D5 - - Bb4 . D5 . G5
F#5 A5 G#5 A5 C6 - Bb5 A5    | F#5 - - D5 . A4 . D5
Eb5 D5 C#5 D5 F#5 - A5 C6    | Bb5 A5 G5 F#5 . A5 . F#5
G5 - D5 Bb4 D5 G5 Bb5 D6     | G5 - - . . . . D5
F5 G5 B5 D6 - B5 G5 F5       | D5 - - F5 . D5 . B4
Eb5 G5 F#5 G5 C6 - Bb5 G5    | Eb5 - - C5 . G5 . Eb5
D5 Bb5 A5 Bb5 D6 - Bb5 G5    | F#5 G5 A5 C6 Bb5 A5 G5 F#5
G5 - . Bb5 . A5 . F#5        | G5 - . G5 - . F5 .
"""
HARMONIA_A = "Gm Gm D7 D7 D7 D7 Gm Gm G7 G7 Cm Cm Gm D7 Gm F7".split()
# Parte B: os metais cantam aberto, em tom maior
METAL_B = """
F5 - - D5 - - Bb4 -    | D5 - - F5 - - - .
G5 - - Eb5 - - C5 -    | Eb5 - - G5 - - - .
A5 - - F5 - - Eb5 -    | C5 - Eb5 - F5 - A5 -
Bb5 - - A5 - G5 - F5   | D5 - - - . F5 F#5 G5
G#5 - - F5 - - D5 -    | G#5 - G5 - F5 - D5 -
G5 - - - Bb5 - - -     | G5 - - E5 - - C#5 -
F5 - - D5 - - F5 -     | B5 - - G5 - - F5 -
Eb5 - G5 - A5 - C6 -   | Bb5 - . Bb5 - . D5 .
"""
HARMONIA_B = "Bb Bb F7 F7 F7 F7 Bb Bb Bb7 Bb7 Eb Eo Bb G7 F7 Bb".split()
ACORDES = {"Gm": "G2 Bb3 D4 G4", "D7": "D3 A3 C4 F#4", "G7": "G2 B3 D4 F4", "Cm": "C3 C4 Eb4 G4",
           "F7": "F2 A3 C4 Eb4", "Bb": "Bb2 Bb3 D4 F4", "Bb7": "Bb2 G#3 D4 F4",
           "Eb": "Eb3 Bb3 Eb4 G4", "Eo": "E3 Bb3 C#4 G4"}


# ---------------------------------------------------------------- instrumentos
def corpo(n, ataque, soltar=0.03):
    """Entra rápido, segura a nota e solta no fim."""
    e = np.minimum(1, np.arange(n) / (TAXA * ataque))
    fim = min(n, int(TAXA * soltar))
    e[n - fim:] *= np.linspace(1, 0, fim)
    return e


def soprar(f, duracao, forcas, ataque, brilho, vibrato=0.006):
    """Instrumento de sopro: os harmônicos agudos entram depois e somem antes."""
    t = tempo(duracao)
    n = len(t)
    tremor = vibrato * np.clip((t - 0.12) * 8, 0, 1) * np.sin(2 * np.pi * 5.6 * t)
    chegada = -0.03 * np.exp(-t * 60)           # a nota escorrega até afinar
    fase = 2 * np.pi * np.cumsum(f * (1 + tremor + chegada)) / TAXA
    onda = np.zeros(n)
    for h, forca in enumerate(forcas, 1):
        if f * h > TAXA * 0.45:
            break
        abrir = np.minimum(1, t / (ataque * (1 + h * brilho))) * np.exp(-t * h * 0.22)
        onda += forca * abrir * (np.sin(h * fase) + 0.5 * np.sin(h * fase * 1.004 + h))
    return onda * corpo(n, ataque)


@functools.lru_cache(maxsize=None)
def metal(f, duracao):                          # trompete e trombone
    return soprar(f, duracao, [1, .95, .85, .7, .55, .42, .32, .24, .17, .12], 0.014, 0.35) * 0.42


@functools.lru_cache(maxsize=None)
def sax(f, duracao):
    onda = soprar(f, duracao, [1, .5, .75, .3, .42, .16, .22, .1, .1], 0.008, 0.2, 0.004) * 0.5
    sopro = np.random.default_rng(int(f)).uniform(-1, 1, len(onda)) * 0.05
    return onda + sopro * corpo(len(onda), 0.004)


@functools.lru_cache(maxsize=None)
def flauta(f, duracao):
    return soprar(f, duracao, [1, .28, .1, .04], 0.03, 0.1, 0.008) * 0.7


@functools.lru_cache(maxsize=None)
def tuba(f, duracao):
    return soprar(f, duracao, [1, .7, .45, .25, .12], 0.012, 0.15, 0) * np.exp(-tempo(duracao) * 3) * 0.7


@functools.lru_cache(maxsize=None)
def cavaquinho(f, duracao):                     # corda beliscada
    t = tempo(duracao)
    som = sum(np.sin(2 * np.pi * f * h * t) / h * np.exp(-t * (7 + 5 * h)) for h in range(1, 7)
              if f * h < TAXA / 2)
    return som * corpo(len(t), 0.002) * 0.5


def chiado(duracao, queda, agudo=True):
    n = int(TAXA * duracao)
    r = sorteio.uniform(-1, 1, n + 1)
    r = np.diff(r) if agudo else np.convolve(r, np.ones(4) / 2, "same")[:n]
    return r * np.exp(-tempo(duracao)[:n] * queda) * corpo(n, 0.001, 0.005)


def caixa(forca):
    """Caixa clara: pele, mais a esteira chiando."""
    t = tempo(0.13)
    pele = np.sin(2 * np.pi * (185 * t + 6 * (1 - np.exp(-t * 60)) / 60 * 10)) * np.exp(-t * 38)
    return forca * (0.6 * chiado(0.13, 20 if forca > .6 else 42) + 0.5 * pele)


def tambor(grave, duracao=0.4, queda=8, batida=0.3):
    """Surdo e alfaia: a nota desce um pouco depois da pancada."""
    t = tempo(duracao)
    fase = 2 * np.pi * np.cumsum(grave * (1 + 0.9 * np.exp(-t * 45))) / TAXA
    som = (np.sin(fase) + 0.35 * np.sin(2.1 * fase) * np.exp(-t * 14)) * np.exp(-t * queda)
    som[:int(TAXA * .03)] += batida * chiado(0.03, 90, False)[:int(TAXA * .03)]
    return som * corpo(len(t), 0.002)


def sino(f, duracao=0.16):                      # agogô e gonguê
    t = tempo(duracao)
    return sum(a * np.sin(2 * np.pi * f * r * t) for r, a in ((1, 1), (1.51, .6), (2.62, .35))
               ) * np.exp(-t * 22) * corpo(len(t), 0.001) * 0.5


def apito(duracao=0.3):
    t = tempo(duracao)
    trinado = 1 + 0.03 * np.sign(np.sin(2 * np.pi * 28 * t))
    return np.sin(2 * np.pi * np.cumsum(2350 * trinado) / TAXA) * corpo(len(t), 0.01) * 0.4


# ---------------------------------------------------------------- frevo
def ler(texto):
    """Devolve [nota, início, duração], contando em semicolcheias."""
    saida = []
    for i, simbolo in enumerate(texto.replace("|", " ").split()):
        if simbolo == "-":
            saida[-1][2] += 1
        elif simbolo != ".":
            saida.append([simbolo, i, 1])
    return saida


def segunda_voz(f, acorde):
    """A nota do acorde logo abaixo da melodia, para os sopros soarem em bloco."""
    notas = [freq(n) * 2 ** o for n in acorde for o in (-1, 0, 1, 2)]
    return max([n for n in notas if n < f * 0.93], default=f / 2)


def frevo(bpm, partes, festa=False, desafinar=1.0):
    """Frevo de rua: sax pergunta, metal responde, tuba anda e a caixa não para."""
    passo = 60 / bpm / 4
    compassos = 16 * len(partes)
    faixa = np.zeros(int(round(TAXA * passo * 8 * compassos)))

    def tocar(som, onde, volume):
        # um tiquinho de atraso nas notas fracas dá o balanço
        somar(faixa, som, (onde + (0.10 if onde % 2 else 0)) * passo, volume, True)

    for p, parte in enumerate(partes):
        base = p * 128
        melodia, harmonia = ler(SAX_A if parte == "A" else METAL_B), \
            HARMONIA_A if parte == "A" else HARMONIA_B
        ocupado = {i + k for _, i, d in melodia for k in range(d)}
        for nota, i, d in melodia:
            f = freq(nota) * desafinar
            acorde = ACORDES[harmonia[i // 8]].split()[1:]
            duracao = round(passo * (d * 0.92 if d > 1 else 0.85), 4)
            instrumento = sax if parte == "A" else metal
            tocar(instrumento(f, duracao), base + i, 0.80)
            tocar(instrumento(segunda_voz(f, acorde), duracao), base + i, 0.44)
            if parte == "A":
                tocar(sax(f / 2, duracao), base + i, 0.26)
            if festa:                           # trompetes dobram a melodia no agudo
                tocar(metal(f * (2 if f < 700 else 1), duracao), base + i, 0.20)

        for c, nome in enumerate(harmonia):
            ini = base + c * 8
            baixo, *resto = ACORDES[nome].split()
            quinta = 1.5 if nome != "Eo" else 1.414
            for i, mult in ((0, 1), (4, quinta if c % 4 != 3 else 1)):  # tuba em cada tempo
                f = freq(baixo) * mult
                tocar(tuba(f if f < 150 else f / 2, round(passo * 3, 4)), ini + i, 0.66)
            if c % 4 == 3:                      # subida da tuba para o próximo acorde
                tocar(tuba(freq(baixo) * 1.122, round(passo * 1.5, 4)), ini + 6, 0.5)
            for n in resto:
                if parte == "A":                # resposta dos metais nos buracos do sax
                    for i in (4, 6):
                        if c % 2 and c * 8 + i not in ocupado:
                            tocar(metal(freq(n), round(passo * 0.8, 4)), ini + i, 0.50)
                    if c % 2 == 0:
                        tocar(metal(freq(n), round(passo * 0.6, 4)), ini + 2, 0.16)
                        tocar(metal(freq(n), round(passo * 0.6, 4)), ini + 6, 0.16)
                    if c == 7:                  # ataque: pá, pá-pá!
                        for i in (3, 4, 6):
                            tocar(metal(freq(n) * 2, round(passo * 0.8, 4)), ini + i, 0.34)
                else:
                    for i in (2, 6):
                        tocar(metal(freq(n), round(passo * 0.6, 4)), ini + i, 0.15)
            if parte == "B":                    # os saxes correm por baixo do canto
                subida = [resto[0], resto[1], resto[2], resto[1]]
                for i in range(8):
                    f = freq(subida[(i + c) % 4]) * (2 if i in (3, 4, 5) else 1)
                    tocar(sax(f, round(passo * 0.8, 4)), ini + i, 0.17 if i % 4 else 0.24)

        for c in range(16):                     # bateria
            ini = base + c * 8
            acentos = (0, 3, 6) if c % 2 == 0 else (1, 2, 4, 6)
            virada = c % 8 == 7
            for i in range(8):
                forca = 1.0 if i in acentos else 0.32
                if virada and i >= 4:           # rufo chamando a próxima frase
                    for k in range(2):
                        tocar(caixa(0.45 + 0.07 * (i - 4) * 2), ini + i + k / 2, 0.52)
                else:
                    tocar(caixa(forca), ini + i, 0.50)
                tocar(chiado(0.05, 70), ini + i, (0.16 if i % 4 == 2 else 0.07) * (1.7 if festa else 1))
            tocar(tambor(88, 0.16, 20), ini, 0.40)          # surdo abafado no um
            tocar(tambor(58, 0.42, 7), ini + 4, 0.85)       # e solto no dois
            if virada:
                tocar(tambor(70, 0.25, 10), ini + 6, 0.8)
            if c % 8 == 0:
                tocar(chiado(1.0, 4.5), ini, 0.30)          # prato
            if festa:
                for i, f in ((0, 880), (2, 660), (3, 660), (5, 880), (6, 660)):
                    tocar(sino(f), ini + i, 0.22)
                if c % 8 in (3, 7):
                    tocar(apito(round(passo * 1.6, 4)), ini + 4, 0.22)
                    tocar(apito(round(passo * 1.6, 4)), ini + 6, 0.22)
                for i in (2, 6):                            # palmas
                    tocar(chiado(0.07, 45, False), ini + i, 0.42)
    return faixa


def frevo_de_bloco(bpm):
    """Para os menus: mais lento, com flauta e cavaquinho, como os blocos líricos."""
    passo = 60 / bpm / 4
    faixa = np.zeros(int(round(TAXA * passo * 8 * 32)))
    for p, (texto, harmonia, instrumento) in enumerate(
            ((METAL_B, HARMONIA_B, flauta), (SAX_A, HARMONIA_A, flauta))):
        base = p * 128
        for nota, i, d in ler(texto):
            f = freq(nota)
            duracao = round(passo * d * 0.95, 4)
            somar(faixa, instrumento(f, duracao), (base + i) * passo, 0.60, True)
            somar(faixa, sax(segunda_voz(f, ACORDES[harmonia[i // 8]].split()[1:]), duracao),
                  (base + i) * passo, 0.16, True)
        for c, nome in enumerate(harmonia):
            ini = (base + c * 8) * passo
            baixo, *resto = ACORDES[nome].split()
            for i, mult in ((0, 1), (4, 1.5)):
                f = freq(baixo) * mult
                somar(faixa, tuba(f if f < 150 else f / 2, round(passo * 3, 4)), ini + i * passo, 0.7, True)
            for i, forca in ((0, .5), (2, 1), (3, .7), (5, .7), (6, 1)):
                for k, n in enumerate(resto):
                    somar(faixa, cavaquinho(freq(n) * 2, 0.22), ini + i * passo + k * 0.008, 0.30 * forca, True)
            somar(faixa, tambor(58, 0.4, 7), ini + 4 * passo, 0.75, True)
            for i in range(8):
                somar(faixa, chiado(0.05, 70), ini + i * passo, 0.16 if i in (2, 6) else 0.06, True)
                if i in (0, 3, 6):
                    somar(faixa, caixa(0.35), ini + i * passo, 0.25, True)
    return faixa


# ---------------------------------------------------------------- maracatu
# Compassos de 16 semicolcheias, em ré menor
RIFE = """
D4 - - F4 - - D4 - . . A3 - C4 - D4 -     | F4 - - G4 - - F4 - . . D4 - C4 - A3 -
D4 - - F4 - - D4 - . . A3 - C4 - D4 -     | G#4 - G4 - F4 - D4 - . . C4 - C#4 - D4 -
A4 - - - G4 - F4 - G4 - - - F4 - D4 -     | F4 - - - Eb4 - D4 - Eb4 - - - D4 - . .
A4 - - - G4 - F4 - G4 - - - A4 - C5 -     | Bb4 - A4 - G4 - E4 - C#4 - E4 - A3 - . .
"""


def maracatu(bpm):
    """Para o chefão: baque virado, com alfaias pesadas, gonguê e metais graves."""
    passo = 60 / bpm / 4
    faixa = np.zeros(int(round(TAXA * passo * 16 * 16)))
    for volta in range(2):
        base = volta * 128
        for nota, i, d in ler(RIFE):
            duracao = round(passo * d * 0.9, 4)
            onde = (base + i) * passo
            somar(faixa, metal(freq(nota), duracao), onde, 0.62, True)
            somar(faixa, metal(freq(nota) / 2, duracao), onde, 0.50, True)
            if volta:                           # na repetição entram os trompetes
                somar(faixa, metal(freq(nota) * 2, duracao), onde, 0.24, True)
        for c in range(8):
            ini = base + c * 16
            for i, forca, grave in ((0, 1.2, 52), (3, .8, 66), (6, 1.1, 52), (10, .8, 66),
                                    (12, 1.2, 52), (14, .6, 66)):
                somar(faixa, tambor(grave, 0.45, 7, 0.6), (ini + i) * passo, forca, True)
            if c % 4 == 3:                      # as alfaias viram
                for i in (8, 9, 11, 13, 15):
                    somar(faixa, tambor(74, 0.3, 10, 0.7), (ini + i) * passo, 0.8, True)
            for i in range(16):
                forca = 0.9 if i in (0, 3, 6, 10, 12) else 0.28
                somar(faixa, caixa(forca), (ini + i) * passo, 0.40, True)
                somar(faixa, chiado(0.06, 50), (ini + i) * passo, 0.13 if i % 2 else 0.07, True)
            for i, f in ((0, 420), (2, 420), (4, 610), (5, 610), (7, 420), (9, 420), (11, 610),
                         (12, 610), (14, 420)):
                somar(faixa, sino(f, 0.2), (ini + i) * passo, 0.30, True)
    return faixa


def estragar(faixa):
    """Fita velha: a velocidade balança, o som fica abafado e com poucos degraus."""
    n = len(faixa)
    t = np.arange(n)
    # senoides com número inteiro de voltas, para a música continuar emendando
    posicao = t + 420 * np.sin(2 * np.pi * 31 * t / n) + 130 * np.sin(2 * np.pi * 97 * t / n)
    torta = np.interp(posicao % n, np.arange(n + 1), np.append(faixa, faixa[0]))
    abafada = (torta + np.roll(torta, 1) + np.roll(torta, 2) + np.roll(torta, 3)) / 4
    maior = np.max(np.abs(abafada))
    return np.round(abafada / maior * 9) / 9 * maior


def mixar(faixa):
    """Segura os picos, para a música ficar cheia sem estourar."""
    nivel = np.sqrt(np.mean(faixa ** 2))
    return np.tanh(faixa / nivel * 0.42)


if __name__ == "__main__":
    # as três versões da fase têm o mesmo tamanho: o jogo toca juntas e troca o volume
    salvar("musica_normal", mixar(frevo(142, "AB")), 0.44)
    salvar("musica_festa", mixar(frevo(142, "AB", festa=True)), 0.47)
    salvar("musica_suja", estragar(mixar(frevo(142, "AB", desafinar=0.955))), 0.42)
    salvar("musica_menu", mixar(frevo_de_bloco(104)), 0.42)
    salvar("musica_chefe", mixar(maracatu(104)), 0.47)
    salvar("musica_final", mixar(frevo(152, "BA", festa=True)), 0.50)
