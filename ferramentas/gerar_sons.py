"""Gera todos os sons do Carnarcade a partir de ondas simples (estilo 8 bits).

Nenhum som foi baixado: tudo nasce das contas abaixo, sem gravacoes.
As musicas ficam em gerar_musicas.py. So e preciso rodar de novo se quiser mudar algum som.
Precisa do numpy:  pip install numpy
Uso:  python ferramentas/gerar_sons.py
"""
import os
import wave

import numpy as np

TAXA = 22050
PASTA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "sons")
sorteio = np.random.default_rng(7)   # semente fixa: o resultado e sempre igual

NOTAS = {"C": 0, "C#": 1, "D": 2, "Eb": 3, "E": 4, "F": 5, "F#": 6,
         "G": 7, "G#": 8, "A": 9, "Bb": 10, "B": 11}


def freq(nota):
    """'A4' -> 440.0"""
    return 440.0 * 2 ** ((NOTAS[nota[:-1]] - 9 + (int(nota[-1]) - 4) * 12) / 12)


def tempo(duracao):
    return np.arange(int(TAXA * duracao)) / TAXA


def envelope(n, ataque=0.005, queda=4.0):
    """O som comeca rapido e vai sumindo; termina em zero para nao estalar."""
    t = np.arange(n) / TAXA
    e = np.minimum(1, t / ataque) * np.exp(-queda * t)
    fim = min(n, int(TAXA * 0.01))
    e[n - fim:] *= np.linspace(1, 0, fim)
    return e


def quadrada(f, duracao, largura=0.5, queda=4.0, f_final=None):
    """Onda quadrada, o timbre classico dos videogames antigos."""
    t = tempo(duracao)
    f_atual = np.linspace(f, f_final or f, len(t))
    fase = np.cumsum(f_atual) / TAXA
    # soma de harmonicos em vez de degrau puro: evita chiado
    onda = np.zeros(len(t))
    for h in range(1, 16):
        if h * max(f, f_final or f) < TAXA / 2:
            onda += np.sin(np.pi * h * largura) / h * np.cos(2 * np.pi * h * fase)
    return onda * envelope(len(t), queda=queda)


def triangular(f, duracao, queda=3.0, f_final=None):
    t = tempo(duracao)
    fase = np.cumsum(np.linspace(f, f_final or f, len(t))) / TAXA
    return (2 * np.abs(2 * (fase % 1) - 1) - 1) * envelope(len(t), queda=queda)


def ruido(duracao, queda=20.0, grave=1):
    """Chiado; 'grave' maior deixa o som mais abafado."""
    n = int(TAXA * duracao)
    r = sorteio.uniform(-1, 1, n + grave)
    r = np.convolve(r, np.ones(grave) / np.sqrt(grave), "valid")[:n]
    return r * envelope(n, ataque=0.001, queda=queda)


def somar(faixa, som, inicio, volume=1.0, dar_volta=False):
    i = int(inicio * TAXA)
    if dar_volta:   # o fim da nota cai no comeco: a musica repete sem emenda
        np.add.at(faixa, (i + np.arange(len(som))) % len(faixa), som * volume)
    else:
        som = som[:len(faixa) - i]
        faixa[i:i + len(som)] += som * volume


def salvar(nome, som, pico=0.8):
    som = som / np.max(np.abs(som)) * pico
    with wave.open(os.path.join(PASTA, nome + ".wav"), "wb") as arq:
        arq.setnchannels(1)
        arq.setsampwidth(2)
        arq.setframerate(TAXA)
        arq.writeframes((som * 32767).astype("<i2").tobytes())
    print(f"{nome}.wav  {len(som) / TAXA:.2f} s")


def sequencia(notas, passo, duracao, largura=0.5, queda=6.0):
    faixa = np.zeros(int(TAXA * (passo * len(notas) + duracao)))
    for i, nota in enumerate(notas):
        if nota:
            somar(faixa, quadrada(freq(nota), duracao, largura, queda), i * passo)
    return faixa


# ---------------------------------------------------------------- efeitos
def efeitos():
    salvar("moeda", sequencia(["B5", "E6"], 0.07, 0.30, 0.25, 9), 0.5)
    salvar("clique", quadrada(520, 0.07, 0.5, 30, 780), 0.45)
    salvar("passo", ruido(0.05, 70, 6), 0.25)

    lixo = np.zeros(int(TAXA * 0.28))          # saco amassando
    for i, v in ((0.0, 0.7), (0.05, 1.0), (0.11, 0.6)):
        somar(lixo, ruido(0.12, 28, 3), i, v)
    somar(lixo, triangular(180, 0.18, 12, 320), 0.04, 1.2)
    salvar("lixo", lixo, 0.6)

    salvar("cabeca", sequencia(["G4", "C5", "E5", "G5", "C6", "E6"],
                               0.075, 0.35, 0.25, 6), 0.6)
    parte = sequencia(["C5", "G5"], 0.09, 0.45, 0.5, 6)     # pegou parte do Galo
    somar(parte, sequencia(["E5", "C6"], 0.09, 0.45, 0.25, 6), 0)
    salvar("parte", parte, 0.6)
    encaixe = triangular(150, 0.3, 12, 55) + ruido(0.3, 30, 5) * 0.6
    somar(encaixe, quadrada(freq("G5"), 0.2, 0.25, 14), 0.03, 0.4)
    salvar("encaixe", encaixe, 0.7)

    salvar("dano", quadrada(330, 0.28, 0.5, 8, 90)
           + ruido(0.28, 18, 4) * 0.6, 0.6)
    rato = np.zeros(int(TAXA * 0.24))          # dois guinchos
    somar(rato, quadrada(1500, 0.09, 0.25, 14, 2300), 0)
    somar(rato, quadrada(1900, 0.12, 0.25, 12, 1300), 0.11)
    salvar("rato", rato, 0.4)
    salvar("alerta", sequencia(["A5", None, "A5"], 0.09, 0.09, 0.5, 14), 0.45)

    derrota = np.zeros(int(TAXA * 1.9))
    for i, (nota, d) in enumerate([("E5", .3), ("Eb5", .3), ("D5", .3), ("C#5", .9)]):
        somar(derrota, quadrada(freq(nota), d, 0.5, 2.5, freq(nota) * 0.96), i * 0.28)
        somar(derrota, triangular(freq(nota) / 4, d, 2), i * 0.28, 1.2)
    salvar("derrota", derrota, 0.65)

    b = 60 / 150                                # fanfarra da vitoria
    vitoria = np.zeros(int(TAXA * 4.2))
    fanfarra = [("G4", 0, .5), ("C5", .5, .5), ("E5", 1, .5), ("G5", 1.5, 1),
                ("E5", 2.5, .5), ("G5", 3, .5), ("A5", 3.5, .5), ("B5", 4, .5),
                ("C6", 4.5, 3.5)]
    for nota, t0, d in fanfarra:
        queda = 1.2 if d > 2 else 3
        somar(vitoria, quadrada(freq(nota), d * b, 0.25, queda), t0 * b)
        somar(vitoria, quadrada(freq(nota) / 2, d * b, 0.5, queda), t0 * b, 0.5)
    for nota in ("C3", "E4", "G4"):
        somar(vitoria, triangular(freq(nota), 3.5 * b, 1), 4.5 * b, 0.8)
    for i in range(12):
        somar(vitoria, ruido(0.10, 35, 1), i * b / 2 * 0.75, 0.25)
    somar(vitoria, ruido(1.2, 4, 1), 4.5 * b, 0.35)
    salvar("vitoria", vitoria, 0.7)


def efeitos_plataforma():
    salvar("pulo", quadrada(260, 0.16, 0.25, 12, 620), 0.35)
    salvar("pisada", quadrada(700, 0.14, 0.25, 14, 180), 0.5)
    salvar("escorregar", triangular(900, 0.35, 5, 1500), 0.4)
    agua = np.zeros(int(TAXA * 0.6))
    somar(agua, ruido(0.5, 8, 5), 0, 1)
    somar(agua, triangular(500, 0.3, 9, 120), 0, 0.8)
    salvar("agua", agua, 0.6)
    salvar("festa", sequencia(["C5", "E5", "G5", "C6", "G5", "C6"], 0.06, 0.25, 0.25, 8), 0.5)
    salvar("tiro", quadrada(880, 0.10, 0.25, 20, 440), 0.35)
    acerto = np.zeros(int(TAXA * 0.16))
    somar(acerto, ruido(0.12, 30, 2), 0, 1)
    somar(acerto, quadrada(200, 0.14, 0.5, 18, 90), 0, 0.8)
    salvar("acerto", acerto, 0.45)
    salvar("compra", sequencia(["E5", "G5", "B5", "E6"], 0.07, 0.35, 0.25, 7), 0.5)
    salvar("negado", sequencia(["C4", "C4"], 0.11, 0.12, 0.5, 8), 0.45)
    risada = np.zeros(int(TAXA * 0.9))
    for i, f in enumerate((330, 300, 280, 255, 230)):       # ha ha ha
        somar(risada, quadrada(f, 0.13, 0.35, 9, f * .7), i * 0.16)
    salvar("risada", risada, 0.5)
    queda = np.zeros(int(TAXA * 0.7))
    somar(queda, triangular(130, 0.5, 6, 35), 0, 1.5)
    somar(queda, ruido(0.6, 9, 6), 0, 1)
    salvar("queda", queda, 0.8)


if __name__ == "__main__":
    os.makedirs(PASTA, exist_ok=True)
    efeitos()
    efeitos_plataforma()
