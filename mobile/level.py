"""O mapa (onde se pisa) e a fase (tudo o que acontece nela)."""
import pygame

import sons
from cenario import Cenario
from config import (ALTURA, BLOCO, CHAO, FESTA_ABAIXO_DE, FESTA_COLETA_MINIMA, LARGURA,
                    LIMPA_COLETAR, LINHAS, POLUICAO_INICIAL, PONTOS_LIXO, SAIR_DO_CHEIO,
                    RETA_FINAL, SUJA_IGNORAR, TEMPO_TENSAO, AMARELO, BRANCO, VERDE)
from efeitos import Efeitos
from enemy import Capanga, Latinha, Mancha, Professor, aviso
from fases import FASES
from fonte import escrever
from galo import PECAS
from imagens import abrir, cortar, existe
from item import TIPOS, Barraca, Lixo, Moeda, PecaDoGalo
from player import Jogador
from sombrinha import Sombrinha

FANTASIAS = ["palhaco", "caboclo", "ursa", "pirata", "bailarina"]


class Bloco:
    def __init__(self, coluna, linha, solido, altura=BLOCO):
        self.area = pygame.Rect(coluna * BLOCO, CHAO - (LINHAS - linha) * BLOCO, BLOCO, altura)
        self.solido = solido


class Mapa:
    """Junta os trechos de letras e responde o que há em cada lugar."""

    def __init__(self, trechos):
        self.linhas = [""] * LINHAS
        self.chao = ""
        for trecho in trechos:
            tamanho = len(trecho[LINHAS])
            for i in range(LINHAS):
                self.linhas[i] += trecho[i].ljust(tamanho)
            self.chao += trecho[LINHAS]
        self.colunas = len(self.chao)
        self.largura = self.colunas * BLOCO
        self.blocos = {}
        for coluna, linha, letra in self.letras("#="):
            self.blocos[coluna, linha] = Bloco(coluna, linha, letra == "#")
        for coluna in range(self.colunas):
            if self.tem_chao(coluna):
                self.blocos[coluna, LINHAS] = Bloco(coluna, LINHAS, True, 200)
        for linha in range(-6, LINHAS + 1):         # paredes nas duas pontas da fase
            for coluna in (-1, self.colunas):
                self.blocos[coluna, linha] = Bloco(coluna, linha, True)

    def letras(self, procuradas):
        for i, linha in enumerate(self.linhas):
            for coluna, letra in enumerate(linha):
                if letra in procuradas:
                    yield coluna, i, letra

    def tem_chao(self, coluna):
        return not 0 <= coluna < self.colunas or self.chao[coluna] == "G"

    def blocos_perto(self, area):
        """Só os blocos em volta da área, para não testar a fase inteira."""
        primeira = (area.top - CHAO) // BLOCO + LINHAS
        ultima = (area.bottom - CHAO) // BLOCO + LINHAS
        for coluna in range(area.left // BLOCO, area.right // BLOCO + 1):
            for linha in range(primeira, min(ultima, LINHAS) + 1):
                if (coluna, linha) in self.blocos:
                    yield self.blocos[coluna, linha]

    def tem_apoio(self, x, y, folga):
        """True se há onde pisar logo abaixo do ponto (x, y)."""
        ponto = pygame.Rect(int(x), int(y), 1, folga)
        return any(b.area.colliderect(ponto) for b in self.blocos_perto(ponto))

    def desenhar_blocos(self, tela, camera):
        for (coluna, linha), bloco in self.blocos.items():
            x = bloco.area.x - int(camera)
            if linha < LINHAS and 0 <= coluna < self.colunas and -BLOCO < x < LARGURA:
                tela.blit(abrir("caixa" if bloco.solido else "tabua"), (x, bloco.area.y))


# de cada humor: primeiro quadro, quantos quadros e quantas voltas do jogo cada um dura
HUMORES = {"normal": (0, 4, 16), "festa": (4, 8, 6), "triste": (12, 4, 22)}


def quadro_do_foliao(tipo, humor, contador):
    primeiro, quantos, ritmo = HUMORES[humor]
    return cortar(tipo, 32)[0][primeiro + contador // ritmo % quantos]


class FoliaoParado:
    """Quem assiste: dança quando a rua está limpa e fica triste quando está suja."""

    def __init__(self, x, tipo):
        self.x, self.tipo, self.contador = x, tipo, x

    def desenhar(self, tela, camera, humor):
        self.contador += 1
        quadro = quadro_do_foliao(self.tipo, humor, self.contador)
        tela.blit(quadro, (self.x - 16 - int(camera), CHAO - 39))


def criar_paletas():
    """As 256 cores que cabem em 8 bits e o cinza de cada uma."""
    cores = [((i >> 5) * 255 // 7, (i >> 2 & 7) * 255 // 7, (i & 3) * 255 // 3) for i in range(256)]
    return cores, [(int(r * .3 + g * .59 + b * .11),) * 3 for r, g, b in cores]


CORES, CINZAS = criar_paletas()


def em_cinza(tela):
    """Tira a cor da imagem. O Pygame do Android é antigo e não tem o grayscale pronto."""
    if hasattr(pygame.transform, "grayscale"):
        return pygame.transform.grayscale(tela)
    pequena = pygame.Surface(tela.get_size(), 0, 8)
    pequena.set_palette(CORES)
    pequena.blit(tela, (0, 0))
    pequena.set_palette(CINZAS)
    return pequena.convert(tela)


class Fase:
    def __init__(self, numero, partida):
        dados = FASES[numero]
        self.numero = numero
        self.nome, self.hora, self.ceu = dados["nome"], dados["hora"], dados["ceu"]
        self.dicas = dados["dicas"]
        self.mapa = Mapa(dados["mapa"])
        self.cenario = Cenario(dados["lugar"], self.mapa.largura)
        nome = "enfeite_" + dados["lugar"]      # o lugar pode ter mais de um: _2, _3...
        self.tipos_de_enfeite = [nome] + [nome + f"_{i}" for i in range(2, 6) if existe(nome + f"_{i}")]
        self.jogador = Jogador(40, CHAO)
        self.sombrinha = Sombrinha()
        self.efeitos = Efeitos()
        self.pontos = partida.pontos
        self.moedas_ganhas = partida.moedas
        self.poluicao = POLUICAO_INICIAL
        self.cheio = False          # barra encheu: devagar, sem cor e música torta
        self.festa = False          # rua limpa: dança, música animada e pontos em dobro
        self.aviso_festa = 0        # tempo que a frase da festa fica na tela
        self.coletados = 0
        self.tensao = 0             # tempo de música animada depois de levar dano
        self.reta_final = False     # passou da marca: música animada até o fim da fase
        self.camera = 0.0
        self.tempo = 0
        self.terminou = False
        self.desbotado = 0.0
        self.colocar_objetos()

    def colocar_objetos(self):
        self.lixos, self.moedas, self.inimigos = [], [], []
        self.folioes, self.enfeites, self.gatilhos = [], [], []
        for coluna, linha, letra in self.mapa.letras("glcformnMLPE"):
            x = coluna * BLOCO + BLOCO // 2
            pes = CHAO - (LINHAS - 1 - linha) * BLOCO
            if letra in TIPOS:
                self.lixos.append(Lixo(TIPOS[letra], x, pes))
            elif letra == "o":
                self.moedas.append(Moeda(x, pes))
            elif letra == "r":
                self.inimigos.append(Capanga(x, pes))
            elif letra == "m":
                self.inimigos.append(Mancha(x, pes))
            elif letra == "L":
                self.gatilhos.append((x, Latinha))
            elif letra == "P":
                self.inimigos.append(Professor(x, pes))
            elif letra == "n":
                self.folioes.append(FoliaoParado(x, FANTASIAS[len(self.folioes) % 5]))
            elif letra == "M":
                self.enfeites.append(x)
            elif letra == "E":
                ultima = self.numero == len(FASES) - 1
                self.saida = Barraca(x, pes) if ultima else PecaDoGalo(PECAS[self.numero], x, pes)
        self.total_lixos = len(self.lixos)
        self.enfeites = [self.arrumar_enfeite(i, x) for i, x in enumerate(self.enfeites)]

    def imagem_do_enfeite(self, i):
        return self.tipos_de_enfeite[i % len(self.tipos_de_enfeite)]

    def arrumar_enfeite(self, i, x):
        """Afasta o enfeite da beira dos buracos e, se der, de quem assiste."""
        meia = abrir(self.imagem_do_enfeite(i)).get_width() // 2
        firmes = []
        for passo in range(0, 200, 4):
            for novo in (x - passo, x + passo):
                colunas = range((novo - meia) // BLOCO, (novo + meia) // BLOCO + 1)
                if all(0 <= c < self.mapa.colunas and self.mapa.tem_chao(c) for c in colunas):
                    if all(abs(f.x - novo) > meia + 10 for f in self.folioes):
                        return novo
                    firmes.append(novo)
        return firmes[0] if firmes else x

    # ------------------------------------------------------------ regras
    def atualizar(self, teclas=None):
        self.tempo += 1
        jogador = self.jogador
        vidas = jogador.vidas
        jogador.escorregando = False
        for inimigo in self.inimigos:       # a mancha avisa antes de o jogador andar
            if isinstance(inimigo, Mancha):
                inimigo.encostar(jogador)
        jogador.atualizar(self.mapa, self.cheio, teclas)
        self.efeitos.passos(jogador)
        if jogador.y > ALTURA + 10:
            self.cair()
        self.soltar_corredores()
        self.usar_sombrinha()
        self.atualizar_inimigos()
        self.recolher()
        self.mover_camera()
        self.conferir_ignorados()
        self.efeitos.atualizar()
        self.aviso_festa = max(0, self.aviso_festa - 1)
        self.escolher_musica(levou_dano=jogador.vidas < vidas)
        if jogador.area.colliderect(self.saida.area):
            self.terminou = True

    def escolher_musica(self, levou_dano):
        """Dano e reta final pedem a música animada; rua suja, a principal torta."""
        self.tensao = TEMPO_TENSAO if levou_dano else max(0, self.tensao - 1)
        if self.jogador.meio > self.mapa.largura * RETA_FINAL:
            self.reta_final = True
        if self.tensao:
            sons.clima("intensa")
        elif self.cheio:
            sons.clima("suja")
        else:
            sons.clima("intensa" if self.reta_final else "normal")

    def cair(self):
        self.jogador.vidas -= 1
        sons.tocar("agua")
        self.jogador.voltar_ao_seguro()

    def soltar_corredores(self):
        """Quando o jogador chega na marca, a latinha entra pela direita."""
        for gatilho in self.gatilhos[:]:
            x, classe = gatilho
            if self.jogador.meio > x - 40:
                self.gatilhos.remove(gatilho)
                entrada = min(self.camera + LARGURA + 60, self.mapa.largura - 20)
                while not self.mapa.tem_chao(int(entrada // BLOCO)):
                    entrada += BLOCO
                self.inimigos.append(classe(entrada, CHAO))
                sons.tocar("alerta")

    def usar_sombrinha(self):
        self.sombrinha.atualizar(self.jogador, self.mapa)
        for ataque in self.sombrinha.ataques(self.jogador):
            for inimigo in self.inimigos:
                pontos = inimigo.apanhar() if ataque.area.colliderect(inimigo.area) else None
                if pontos is None:          # não encostou, ou não dá para acertar agora
                    continue
                self.efeitos.estouro(inimigo.area.center)
                sons.tocar("acerto")
                if pontos:
                    self.ganhar(pontos, inimigo.area.center)
                if ataque.some_ao_acertar:
                    ataque.vivo = False
                    break

    def atualizar_inimigos(self):
        for inimigo in self.inimigos:
            longe = abs(inimigo.area.centerx - self.jogador.meio) > LARGURA
            if longe and isinstance(inimigo, Capanga):
                continue
            inimigo.atualizar(self.mapa, self.jogador)
            if not isinstance(inimigo, Mancha):
                pontos = inimigo.encostar(self.jogador)
                if pontos:
                    self.ganhar(pontos, inimigo.area.center)
        for professor in [i for i in self.inimigos if isinstance(i, Professor) and i.prova]:
            self.inimigos.append(professor.entregar_prova())
        self.inimigos = [i for i in self.inimigos if i.vivo]

    def recolher(self):
        area = self.jogador.area.inflate(8, 6)
        for lixo in self.lixos[:]:
            if area.colliderect(lixo.area):
                self.lixos.remove(lixo)
                self.coletados += 1
                self.sujar(-LIMPA_COLETAR - (SUJA_IGNORAR if lixo.ignorado else 0))
                self.ganhar(PONTOS_LIXO * (2 if self.festa else 1), lixo.area.center)
                self.efeitos.estouro(lixo.area.center)
                sons.tocar("lixo")
        for moeda in self.moedas[:]:
            if area.colliderect(moeda.area):
                self.moedas.remove(moeda)
                self.moedas_ganhas += 1
                self.efeitos.estouro(moeda.area.center, [AMARELO, BRANCO], 5)
                sons.tocar("moeda")

    def ganhar(self, pontos, onde):
        self.pontos += pontos
        self.efeitos.texto("+" + str(pontos), onde, AMARELO if self.festa else BRANCO)

    def conferir_ignorados(self):
        for lixo in self.lixos:
            if lixo.ficou_para_tras(self.camera):
                lixo.ignorado = True
                self.sujar(SUJA_IGNORAR)

    def sujar(self, quanto):
        self.poluicao = max(0, min(100, self.poluicao + quanto))
        if self.poluicao >= 100 and not self.cheio:
            self.cheio = True
            sons.tocar("alerta")
        elif self.poluicao < SAIR_DO_CHEIO:
            self.cheio = False
        festa = self.poluicao < FESTA_ABAIXO_DE and self.coletados >= FESTA_COLETA_MINIMA
        if festa and not self.festa:
            sons.tocar("festa")
            self.aviso_festa = 150
        self.festa = festa

    def limpeza(self):
        """De 0 a 100: quanto do lixo da fase foi recolhido."""
        return round(100 * self.coletados / self.total_lixos)

    def mover_camera(self):
        alvo = self.jogador.meio - LARGURA * (0.58 if self.jogador.para_esquerda else 0.40)
        self.camera += (alvo - self.camera) * 0.07
        self.camera = max(0, min(self.camera, self.mapa.largura - LARGURA))

    # ------------------------------------------------------------ desenho
    def desenhar(self, tela):
        camera = int(self.camera)
        avanco = self.jogador.meio / self.mapa.largura
        hora = self.ceu[0] + (self.ceu[1] - self.ceu[0]) * avanco
        self.cenario.desenhar_fundo(tela, camera, hora)
        self.cenario.desenhar_chao(tela, camera, self.mapa)
        for i, x in enumerate(self.enfeites):
            imagem = self.cenario.tingir(self.imagem_do_enfeite(i))
            tela.blit(imagem, (x - imagem.get_width() // 2 - camera, CHAO + 1 - imagem.get_height()))
        humor = "triste" if self.poluicao > 70 else "festa" if self.festa else "normal"
        for foliao in self.folioes:
            foliao.desenhar(tela, camera, humor)
        self.desbotar(tela)

        # o que importa para jogar é desenhado depois e nunca perde a cor
        self.mapa.desenhar_blocos(tela, camera)
        self.saida.desenhar(tela, camera)
        for coisa in self.lixos + self.moedas + self.inimigos:
            if -60 < coisa.area.x - camera < LARGURA + 60:
                coisa.desenhar(tela, camera)
        self.jogador.desenhar(tela, camera)
        for sombrinha in self.sombrinha.voando:
            sombrinha.desenhar(tela, camera)
        self.efeitos.desenhar(tela, camera)
        self.avisar_corredores(tela, camera)
        if self.festa:
            self.efeitos.confete(tela, self.tempo)

    def desbotar(self, tela):
        """Quanto mais poluída, mais cinza a cidade fica."""
        alvo = 0.85 if self.cheio else max(0, (self.poluicao - 45) / 100)
        self.desbotado += (alvo - self.desbotado) * 0.05
        if self.desbotado > 0.02:
            cinza = em_cinza(tela)
            cinza.set_alpha(int(255 * self.desbotado))
            tela.blit(cinza, (0, 0))

    def avisar_corredores(self, tela, camera):
        for inimigo in self.inimigos:
            if isinstance(inimigo, Latinha) and inimigo.area.left > camera + LARGURA:
                if self.tempo // 6 % 2:
                    aviso(tela, LARGURA - 14, inimigo.area.centery - 6)

    def desenhar_dicas(self, tela):
        for x, frase in self.dicas:
            if -10 < self.jogador.meio - x < 230:
                escrever(tela, frase, (LARGURA // 2, 62), 1, BRANCO)
                break
        if self.cheio and self.tempo // 20 % 3:
            escrever(tela, "Cidade suja! Recolha lixo.", (LARGURA // 2, 40), 1, (255, 130, 120))
        elif self.festa and self.aviso_festa:
            escrever(tela, "Folia limpa: pontos em dobro!", (LARGURA // 2, 40), 1, VERDE)
