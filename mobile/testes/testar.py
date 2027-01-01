"""Testa o jogo sem abrir janela, com dedos de mentira. Rode: python testes/testar.py

Para ir mais rápido, rode partes separadas ao mesmo tempo: menus, fases 1 2, fases 3 4, luta, resto.
Com FOTOS=pasta no ambiente, também salva fotos das telas nela.
"""
import os
import random
import sys
import tempfile
import time

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"
os.environ["ANDROID_PRIVATE"] = tempfile.mkdtemp()      # não mexe no progresso de ninguém
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

import pygame

# O Pygame do Android é o 2.1.0: some com o que ele não tem, para o teste reclamar
for nome in [n for n in dir(pygame) if n.startswith("APP_")]:
    delattr(pygame, nome)
if hasattr(pygame.transform, "grayscale"):
    del pygame.transform.grayscale

import config
import main
import sons
from fases import FASES
from partida import Partida
from toque import largura_da_tela

FOTOS = os.environ.get("FOTOS")
jogo = main.Carnarcade()
L = jogo.controles.largura


def foto(nome):
    if FOTOS:
        pygame.image.save(pygame.display.get_surface(), os.path.join(FOTOS, nome + ".png"))


def dedo(tipo, x, y, numero=1):
    pygame.event.post(pygame.event.Event(tipo, touch_id=1, finger_id=numero, x=x / L, y=y / 270,
                                         dx=0, dy=0, pressure=1))


def tocar_menu(x, y):
    """Toque em um menu: o Android manda como mouse. x e y contam a partir do canto do jogo."""
    pygame.event.post(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, touch=True,
                                         pos=(x + jogo.controles.margem, y)))
    jogo.quadro()


def voltas(n):
    for _ in range(n):
        jogo.quadro()


def testar_tamanhos():
    for tamanho, certo in (((1920, 1080), 480), ((1080, 2400), 600), ((1600, 720), 600), ((2048, 1536), 480)):
        assert largura_da_tela(tamanho) == certo, (tamanho, largura_da_tela(tamanho))


def testar_menus():
    voltas(40)
    foto("menu")
    for nome in ("opcoes", "ajuda", "creditos"):
        tocar_menu(*jogo.tela.botoes.areas[nome].center)
        assert jogo.nome == nome
        voltas(20)
        foto(nome)
        pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_AC_BACK))
        voltas(1)
        assert jogo.nome == "menu"
    tocar_menu(*jogo.tela.botoes.areas["jogar"].center)
    voltas(20)
    foto("escolha")
    tocar_menu(*jogo.tela.areas["masculino"].center)
    assert jogo.nome == "historia"
    voltas(200)
    foto("historia")
    tocar_menu(240, 135)
    assert jogo.nome == "jogo"


def testar_toques():
    """Dois dedos ao mesmo tempo, arrastar o polegar, pausar e voltar."""
    jogador = jogo.tela.jogador()
    dedo(pygame.FINGERDOWN, 98, 232, 1)
    voltas(40)
    assert jogador.vx > 1
    dedo(pygame.FINGERDOWN, L - 36, 230, 2)
    voltas(4)
    assert jogador.vy < 0 and jogador.vx > 1
    foto("dois_dedos")
    dedo(pygame.FINGERUP, L - 36, 230, 2)
    dedo(pygame.FINGERMOTION, 30, 232, 1)
    voltas(60)
    assert jogador.vx < 0
    dedo(pygame.FINGERUP, 30, 232, 1)
    voltas(30)
    assert jogador.vx == 0
    dedo(pygame.FINGERDOWN, *jogo.controles.botoes["pausa"][0], 3)
    voltas(2)
    assert jogo.tela.pausado and not jogo.controles.dedos
    foto("pausa")
    tocar_menu(*jogo.tela.botoes.areas["voltar"].center)
    assert not jogo.tela.pausado
    pygame.event.post(pygame.event.Event(main.SAIU_DA_FRENTE[0]))
    voltas(1)
    assert jogo.tela.pausado
    jogo.voltar()
    assert not jogo.tela.pausado


def testar_sombrinha():
    """Os botões vermelho e roxo: bater, arremessar e esperar o descanso."""
    jogo.partida.nova()
    jogo.trocar_tela("jogo")
    voltas(30)
    jogador, sombrinha = jogo.tela.jogador(), jogo.tela.fase.sombrinha
    dedo(pygame.FINGERDOWN, L - 102, 236, 2)
    voltas(8)
    assert jogador.acao == "bater" and sombrinha.restantes == 5
    dedo(pygame.FINGERUP, L - 102, 236, 2)
    voltas(30)
    for espera, restantes in ((40, 4), (150, 4), (30, 3)):      # o segundo toque é no descanso e não vale
        dedo(pygame.FINGERDOWN, L - 48, 168, 3)
        voltas(10)
        foto(f"sombrinha{restantes}")
        assert sombrinha.restantes == restantes, sombrinha.restantes
        dedo(pygame.FINGERUP, L - 48, 168, 3)
        voltas(espera)


def jogar_fase(numero, tentativa):
    """Joga só com os dedos. Vidas de sobra: aqui importa chegar ao fim, não a dificuldade."""
    random.seed(numero * 10 + tentativa)
    jogo.partida.fase = numero
    jogo.trocar_tela("jogo")
    fase, jogador = jogo.tela.fase, jogo.tela.jogador()
    folga, pulando = 18, 0
    dedo(pygame.FINGERDOWN, 98, 232, 1)
    for volta in range(5000):
        jogador.vidas = 9
        perigo = any(0 < i.area.centerx - jogador.meio < 46 and i.area.height > 5 for i in fase.inimigos)
        pular = not jogador.chao_a_frente(fase.mapa, folga) or perigo or random.random() < 0.01 * tentativa
        if pulando:
            pulando -= 1
            if not pulando:
                dedo(pygame.FINGERUP, L - 36, 230, 2)
        elif pular and jogador.no_chao:
            dedo(pygame.FINGERDOWN, L - 36, 230, 2)
            pulando = 24
        if jogador.tonto in (21, 29):
            folga = random.choice((6, 12, 18, 24))
        if volta % 700 < 40 and tentativa and volta > 700:       # preso: recua um pouco
            dedo(pygame.FINGERMOTION, 30, 232, 1)
        else:
            dedo(pygame.FINGERMOTION, 98, 232, 1)
        jogo.quadro()
        if volta == 300:
            foto(f"fase{numero + 1}")
        if jogo.nome != "jogo":
            return True
    return False


def testar_fases(numeros):
    for numero in numeros:
        assert any(jogar_fase(numero, t) for t in range(5)), FASES[numero]["nome"]
        assert jogo.nome == "resultado"
        print("fase", numero + 1, "terminou")
    voltas(120)
    foto("resultado")
    tocar_menu(240, 135)
    assert jogo.nome == ("loja" if jogo.partida.no_chefe else "jogo")


def testar_loja_e_luta():
    random.seed(5)
    jogo.partida.nova()
    jogo.partida.moedas = 20
    jogo.trocar_tela("loja")
    voltas(20)
    tocar_menu(*jogo.tela.areas["serpentina"].center)       # o primeiro toque só marca
    assert jogo.nome == "loja" and jogo.partida.moedas == 20
    voltas(10)
    foto("loja")
    tocar_menu(*jogo.tela.areas["serpentina"].center)
    assert jogo.nome == "luta" and jogo.partida.moedas == 5
    luta, jogador = jogo.tela.luta, jogo.tela.jogador()
    dedo(pygame.FINGERDOWN, L - 102, 236, 2)
    dedo(pygame.FINGERDOWN, 98, 232, 1)
    for volta in range(9000):
        jogador.vidas = 5
        distancia = luta.chefe.meio - jogador.meio
        virar = (distancia < 0) != jogador.para_esquerda
        if abs(distancia) > 130 or virar:
            dedo(pygame.FINGERMOTION, 98 if distancia > 0 else 30, 232, 1)
        else:
            dedo(pygame.FINGERMOTION, 200, 60, 1)
        if volta % 70 == 0:
            dedo(pygame.FINGERDOWN, L - 30, 230, 3)
        elif volta % 70 == 20:
            dedo(pygame.FINGERUP, L - 30, 230, 3)
        jogo.quadro()
        if volta == 260:
            foto("luta")
        if jogo.nome != "luta":
            break
    assert jogo.nome == "final", jogo.nome
    voltas(280)
    foto("final")
    tocar_menu(240, 135)
    assert jogo.nome == "menu"


def testar_musicas():
    """Principal no começo, animada com dano e na reta final, torta na rua suja, e a do chefão."""
    jogo.partida.nova()
    jogo.trocar_tela("menu")
    jogo.trocar_tela("jogo")
    fase = jogo.tela.fase
    voltas(40)
    assert sons._faixa == "normal"
    fase.jogador.vidas = 9
    fase.cair()                         # fora de atualizar: avisa o dano na mão
    fase.escolher_musica(levou_dano=True)
    voltas(40)
    assert sons._faixa == "intensa" and sons._volume == 1
    jogo.tela.pausar(True)
    sons.clima("normal")
    voltas(40)
    assert sons._faixa == "intensa"     # pausado não troca
    jogo.tela.pausar(False)
    fase.tensao = 0
    voltas(40)
    assert sons._faixa == "normal"
    fase.sujar(100)
    voltas(40)
    assert sons._faixa == "suja"
    fase.sujar(-100)
    fase.lixos, fase.inimigos, fase.gatilhos = [], [], []
    fase.jogador.__init__(fase.mapa.largura * config.RETA_FINAL + 5, config.CHAO)
    voltas(40)
    assert sons._faixa == "intensa"
    jogo.trocar_tela("luta")
    assert sons._musica == "chefe" and sons._faixa is None and pygame.mixer.music.get_busy()
    jogo.trocar_tela("menu")
    assert sons._musica == "menu"


def testar_o_resto():
    jogo.trocar_tela("derrota")
    voltas(30)
    foto("derrota")
    jogo.partida.fase = 0
    jogo.trocar_tela("jogo")
    jogo.tela.fase.sujar(100)           # cidade sem cor
    voltas(200)
    foto("suja")
    jogo.partida.fase, jogo.partida.moedas = 3, 27      # o progresso salvo volta igual
    jogo.partida.salvar()
    assert os.path.exists(os.path.join(config.PASTA_SALVOS, "progresso.json"))
    outra = Partida()
    outra.carregar()
    assert (outra.fase, outra.moedas) == (3, 27)
    inicio = time.perf_counter()
    jogo.relogio.tick()
    voltas(300)
    print(f"cada volta leva {(time.perf_counter() - inicio) / 300 * 1000:.1f} ms")


print("pygame", pygame.version.ver, "- tela", L, "x 270")
parte = sys.argv[1] if len(sys.argv) > 1 else "tudo"
if parte in ("menus", "tudo"):
    testar_tamanhos()
    testar_menus()
    testar_toques()
    testar_sombrinha()
if parte in ("fases", "tudo"):
    testar_fases([int(n) - 1 for n in sys.argv[2:]] or range(len(FASES)))
if parte in ("luta", "tudo"):
    testar_loja_e_luta()
if parte in ("musicas", "tudo"):
    testar_musicas()
if parte in ("resto", "tudo"):
    testar_o_resto()
print("Tudo certo:", parte, *sys.argv[2:])
