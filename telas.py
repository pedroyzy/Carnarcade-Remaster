"""Todas as telas. Cada uma tem os mesmos quatro métodos:

entrar()             chamada quando a tela aparece
tratar_evento(e)     devolve o nome da próxima tela, ou None
atualizar()          idem, a cada quadro
desenhar(tela)
"""
import math

import pygame

import galo
import sons
from armas import ARMAS
from cenario import Cenario
from chefe import LutaFinal
from config import (ALTURA, AMARELO, AZUL, BRANCO, CHAO, CINZA, ESCURO, LARGURA, PONTOS_LIMPEZA,
                    PONTOS_VIDA, ROSA, VERDE, VERMELHO, VIDAS_NA_LUTA)
from efeitos import Efeitos
from fases import FASES
from fonte import escrever
from imagens import abrir, cortar
from level import Fase, quadro_do_foliao
from player import desenhar_personagem
from ui import (ListaDeBotoes, caixa, painel_da_fase, painel_moedas, painel_pontos,
                painel_sombrinhas, painel_vidas)

CONFIRMAR = (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE)
MEIO = LARGURA // 2


def confirmou(evento):
    return (evento.type == pygame.KEYDOWN and evento.key in CONFIRMAR
            or evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1)


def escurecer(tela, forca=140):
    veu = pygame.Surface((LARGURA, ALTURA), pygame.SRCALPHA)
    veu.fill((*ESCURO, forca))
    tela.blit(veu, (0, 0))


class Tela:
    musica = "menu"

    def __init__(self, partida):
        self.partida = partida
        self.tempo = 0

    def entrar(self):
        self.tempo = 0

    def tratar_evento(self, evento):
        return None

    def atualizar(self):
        self.tempo += 1
        return None


class ChaoInteiro:
    """Mapa de mentira para os menus: chão sem buraco."""

    @staticmethod
    def tem_chao(coluna):
        return True


class FundoDeMenu:
    """A ponte passando devagar atrás dos menus."""

    def __init__(self, hora=0.75):
        self.cenario = Cenario("ponte", 9999)
        self.hora = hora
        self.camera = 0.0

    def desenhar(self, tela, escuro=0):
        self.camera += 0.4
        self.cenario.desenhar_fundo(tela, self.camera, self.hora)
        self.cenario.desenhar_chao(tela, self.camera, ChaoInteiro)
        if escuro:
            escurecer(tela, escuro)


# ---------------------------------------------------------------- menus
class Menu(Tela):
    def __init__(self, partida, fundo):
        super().__init__(partida)
        self.fundo = fundo
        self.montar()

    def montar(self):
        botoes = [("jogar", "Novo jogo"), ("opcoes", "Opções"), ("ajuda", "Como jogar"),
                  ("creditos", "Créditos"), ("sair", "Sair")]
        if self.partida.comecou:
            botoes.insert(0, ("continuar", "Continuar"))
        self.botoes = ListaDeBotoes(botoes, (MEIO, 116 if len(botoes) < 6 else 108), espaco=5)

    def entrar(self):
        super().entrar()
        self.montar()

    def tratar_evento(self, evento):
        escolha = self.botoes.tratar_evento(evento)
        if escolha == "jogar":
            self.partida.nova()
            return "escolha"
        if escolha == "continuar":
            return "loja" if self.partida.no_chefe else "jogo"
        return escolha

    def desenhar(self, tela):
        self.fundo.desenhar(tela)
        for i, letra in enumerate("CARNARCADE"):
            y = 50 + round(4 * math.sin(self.tempo / 16 + i * 0.6))
            cor = (AMARELO, ROSA, (86, 220, 226), VERDE, (250, 146, 50))[i % 5]
            escrever(tela, letra, (MEIO - 135 + i * 30, y), 5, cor)
        desenhar_personagem(tela, "feminino", "danca", self.tempo, 84, CHAO + 4, escala=2)
        desenhar_personagem(tela, "masculino", "danca", self.tempo + 20, 396, CHAO + 4, True, 2)
        self.botoes.desenhar(tela)
        if self.partida.recorde:
            escrever(tela, f"Recorde {self.partida.recorde:06d}", (MEIO, 10), 1, BRANCO)


class Escolha(Tela):
    """Escolha entre a personagem feminina e o personagem masculino."""

    def __init__(self, partida, fundo):
        super().__init__(partida)
        self.fundo = fundo
        self.areas = {"feminino": pygame.Rect(92, 66, 136, 150),
                      "masculino": pygame.Rect(252, 66, 136, 150)}

    def marcar(self, quem):
        if quem != sons.opcoes["personagem"]:
            sons.opcoes["personagem"] = quem
            sons.salvar()
            sons.tocar("clique")

    def tratar_evento(self, evento):
        if evento.type == pygame.KEYDOWN:
            if evento.key in (pygame.K_LEFT, pygame.K_a):
                self.marcar("feminino")
            elif evento.key in (pygame.K_RIGHT, pygame.K_d):
                self.marcar("masculino")
            elif evento.key in CONFIRMAR:
                return "historia"
        elif evento.type in (pygame.MOUSEMOTION, pygame.MOUSEBUTTONDOWN):
            for quem, area in self.areas.items():
                if area.collidepoint(evento.pos):
                    self.marcar(quem)
                    if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
                        return "historia"
        return None

    def desenhar(self, tela):
        self.fundo.desenhar(tela, 150)
        escrever(tela, "Quem vai jogar?", (MEIO, 36), 2, AMARELO)
        for quem, area in self.areas.items():
            marcado = quem == sons.opcoes["personagem"]
            caixa(tela, area, VERDE if marcado else AZUL, AMARELO if marcado else CINZA)
            desenhar_personagem(tela, quem, "danca" if marcado else "parado", self.tempo,
                                area.centerx - 8, area.bottom - 34, escala=2)
            escrever(tela, quem, (area.centerx, area.bottom - 14), 1,
                     AMARELO if marcado else BRANCO)
        escrever(tela, "Setas escolhem. Enter confirma.", (MEIO, 240), 1)


class Historia(Tela):
    LINHAS = ["O Rei do Lixo desmontou o Galo", "da Madrugada e espalhou as peças", "pelo Recife.", "",
              "Você tem até o amanhecer para", "atravessar a cidade, recolher o lixo",
              "e montar o Galo na ponte."]

    def __init__(self, partida, fundo):
        super().__init__(partida)
        self.fundo = fundo

    def tratar_evento(self, evento):
        if confirmou(evento) and self.tempo > 15:
            return "jogo"
        return None

    def desenhar(self, tela):
        self.fundo.desenhar(tela, 170)
        galo.desenhar(tela, 14, 60, 0)
        quadros, _ = cortar("chefe_risada", 144)
        tela.blit(quadros[self.tempo // 7 % len(quadros)], (340, 104))
        letras = self.tempo                       # o texto vai aparecendo
        for i, linha in enumerate(self.LINHAS):
            escrever(tela, linha[:max(0, letras)], (MEIO - 6, 52 + i * 15), 1, BRANCO)
            letras -= len(linha)
        escrever(tela, "Enter para começar", (MEIO, 246), 1, AMARELO)


class Opcoes(Tela):
    LINHAS = [("musica", "Música"), ("efeitos", "Efeitos"), ("tela_cheia", "Tela cheia"),
              ("menu", "Voltar")]

    def __init__(self, partida, fundo, aplicar_tela):
        super().__init__(partida)
        self.fundo, self.aplicar_tela = fundo, aplicar_tela
        self.lista = ListaDeBotoes(self.LINHAS, (MEIO, 92), largura=250, altura=26, espaco=8)

    def quadrinhos(self, nome):
        area = self.lista.areas[nome]
        return [pygame.Rect(area.x + 98 + i * 12, area.y + 7, 10, 12) for i in range(10)]

    def tratar_evento(self, evento):
        nome = self.lista.marcado
        if evento.type == pygame.KEYDOWN and evento.key in (pygame.K_LEFT, pygame.K_RIGHT):
            if nome in ("musica", "efeitos"):
                self.mudar(nome, sons.opcoes[nome] + (1 if evento.key == pygame.K_RIGHT else -1))
            return None
        escolha = self.lista.tratar_evento(evento)
        if escolha in ("musica", "efeitos") and evento.type == pygame.MOUSEBUTTONDOWN:
            inicio = self.quadrinhos(escolha)[0].x
            if evento.pos[0] > inicio - 12:
                self.mudar(escolha, (evento.pos[0] - inicio) // 12 + 1)
        elif escolha == "tela_cheia":
            sons.opcoes["tela_cheia"] = not sons.opcoes["tela_cheia"]
            self.aplicar_tela()
            sons.salvar()
        elif escolha == "menu":
            return "menu"
        return None

    def mudar(self, nome, valor):
        sons.opcoes[nome] = max(0, min(10, valor))
        sons.aplicar_volume()
        sons.salvar()
        sons.tocar("moeda")

    def desenhar(self, tela):
        self.fundo.desenhar(tela, 150)
        escrever(tela, "Opções", (MEIO, 44), 3, AMARELO)
        for nome, rotulo in self.LINHAS:
            area = self.lista.areas[nome]
            marcado = nome == self.lista.marcado
            cor = AMARELO if marcado else BRANCO
            caixa(tela, area, AZUL, AMARELO if marcado else CINZA)
            if nome == "menu":
                escrever(tela, rotulo, area.center, 1, cor)
                continue
            escrever(tela, rotulo, (area.x + 12, area.centery), 1, cor, "esquerda")
            if nome == "tela_cheia":
                ligada = sons.opcoes[nome]
                escrever(tela, "Ligada" if ligada else "Desligada", (area.x + 158, area.centery), 1, cor)
            else:
                for i, quadrado in enumerate(self.quadrinhos(nome)):
                    pygame.draw.rect(tela, VERDE if i < sons.opcoes[nome] else CINZA, quadrado)
        escrever(tela, "Setas mudam o volume", (MEIO, 246), 1)


class Ajuda(Tela):
    def __init__(self, partida, fundo):
        super().__init__(partida)
        self.fundo = fundo

    def tratar_evento(self, evento):
        return "menu" if confirmou(evento) else None

    def desenhar(self, tela):
        self.fundo.desenhar(tela, 185)
        escrever(tela, "Como jogar", (MEIO, 24), 2, AMARELO)
        for i, (tecla, frase) in enumerate((
                ("Setas ou A e D", "andar"), ("Espaço ou seta para cima", "pular"),
                ("X", "bater, ou usar a arma na luta"),
                ("C", "jogar a sombrinha, 5 por fase"), ("Esc", "pausar"))):
            escrever(tela, tecla, (MEIO - 10, 44 + i * 14), 1, (86, 220, 226), "direita")
            escrever(tela, frase, (MEIO + 10, 44 + i * 14), 1, BRANCO, "esquerda")
        coisas = [("garrafa", "Recolha os quatro tipos de lixo."),
                  ("moeda", "Junte moedas para comprar uma arma."),
                  ("capanga_parado", "Pule em cima do capanga ou fuja dele."),
                  ("latinha", "Pule a latinha e as provas do professor."),
                  ("mancha", "A mancha faz escorregar.")]
        for i, (imagem, frase) in enumerate(coisas):
            y = 122 + i * 22
            largura = {"moeda": 14, "capanga_parado": 32, "latinha": 16, "mancha": 48}.get(imagem)
            desenho = cortar(imagem, largura)[0][self.tempo // 8 % len(cortar(imagem, largura)[0])] if largura else abrir(imagem)
            tela.blit(desenho, desenho.get_rect(center=(84, y)))
            escrever(tela, frase, (118, y), 1, BRANCO, "esquerda")
        escrever(tela, "Enter para voltar", (MEIO, 254), 1, AMARELO)


class Creditos(Ajuda):
    LINHAS = ["Ideia e direção: Pedro Rocha", "", "Programação, desenhos e sons", "feitos com o Claude (IA)", "",
              "Rei do Lixo e capanga animados", "a partir das imagens do Pedro", "",
              "Lugares desenhados a partir de fotos", "do Recife e da Arena Pernambuco"]

    def desenhar(self, tela):
        self.fundo.desenhar(tela, 170)
        escrever(tela, "Créditos", (MEIO, 30), 3, AMARELO)
        for i, linha in enumerate(self.LINHAS):
            escrever(tela, linha, (MEIO, 72 + i * 15), 1, BRANCO)
        escrever(tela, "Enter para voltar", (MEIO, 250), 1, AMARELO)


# ---------------------------------------------------------------- partida
class ComPausa(Tela):
    """Parte igual da fase e da luta: a pausa."""

    def entrar(self):
        super().entrar()
        self.pausado = False
        self.botoes = ListaDeBotoes([("voltar", "Continuar"), ("menu", "Sair para o menu")],
                                    (MEIO, 130))

    def pausar(self, ligar):
        self.pausado = ligar
        sons.pausar(ligar)

    def tratar_evento(self, evento):
        if evento.type == pygame.KEYDOWN and evento.key in (pygame.K_ESCAPE, pygame.K_p):
            self.pausar(not self.pausado)
        elif self.pausado:
            escolha = self.botoes.tratar_evento(evento)
            if escolha:
                self.pausar(False)
            return "menu" if escolha == "menu" else None
        else:
            self.jogador().tratar_evento(evento)
        return None

    def desenhar_pausa(self, tela):
        if self.pausado:
            escurecer(tela, 160)
            escrever(tela, "Pausa", (MEIO, 90), 3, AMARELO)
            self.botoes.desenhar(tela)


class Jogo(ComPausa):
    musica = "fase"

    def entrar(self):
        super().entrar()
        self.fase = Fase(self.partida.fase, self.partida)

    def jogador(self):
        return self.fase.jogador

    def atualizar(self):
        if self.pausado:
            return None
        super().atualizar()
        self.fase.atualizar()
        if self.fase.jogador.vidas <= 0:
            return "derrota"
        if self.fase.terminou:
            return self.concluir()
        return None

    def concluir(self):
        fase, partida = self.fase, self.partida
        partida.resumo = {
            "nome": fase.nome, "coletados": fase.coletados, "total": fase.total_lixos,
            "limpeza": fase.limpeza(), "vidas": fase.jogador.vidas,
            "bonus_limpeza": fase.limpeza() * PONTOS_LIMPEZA,
            "bonus_vidas": fase.jogador.vidas * PONTOS_VIDA}
        partida.pontos = fase.pontos + partida.resumo["bonus_limpeza"] + partida.resumo["bonus_vidas"]
        partida.moedas = fase.moedas_ganhas
        if partida.fase == len(FASES) - 1:
            partida.no_chefe = True         # a última peça está com o chefão
        else:
            partida.fase += 1
        partida.salvar()
        return "resultado"

    def desenhar(self, tela):
        self.fase.desenhar(tela)
        painel_da_fase(tela, self.fase)
        if self.tempo < 150:                # placa com o nome do lugar
            entrada = max(0, 20 - self.tempo) ** 2 - max(0, self.tempo - 130) ** 2
            escrever(tela, f"Fase {self.fase.numero + 1}", (MEIO + entrada, 82), 2, BRANCO)
            escrever(tela, self.fase.nome, (MEIO - entrada, 108), 3, AMARELO)
            escrever(tela, self.fase.hora, (MEIO + entrada, 132), 1, BRANCO)
        else:
            self.fase.desenhar_dicas(tela)
        self.desenhar_pausa(tela)


class Resultado(Tela):
    """Conta dos pontos e a peça nova caindo no Galo."""
    musica = None

    def entrar(self):
        super().entrar()
        self.efeitos = Efeitos()
        self.fundo = Cenario("ponte", LARGURA)
        self.dados = self.partida.resumo
        # na última fase não tem peça ainda: ela está com o chefão
        self.pecas = len(FASES) - 1 if self.partida.no_chefe else self.partida.fase
        self.tem_peca = not self.partida.no_chefe
        sons.tocar("parte")

    def tratar_evento(self, evento):
        if confirmou(evento) and self.tempo > 40:
            if self.tem_peca and self.tempo < 100:
                self.tempo = 100            # primeira vez só apressa a animação
                self.encaixar()
                return None
            return "loja" if self.partida.no_chefe else "jogo"
        return None

    def encaixar(self):
        sons.tocar("encaixe")
        self.efeitos.estouro((370, 130), quantas=26, forca=3)

    def atualizar(self):
        super().atualizar()
        self.efeitos.atualizar()
        if self.tem_peca and self.tempo == 100:
            self.encaixar()

    def desenhar(self, tela):
        self.fundo.desenhar_fundo(tela, 300, 2)
        self.fundo.desenhar_chao(tela, 300, ChaoInteiro)
        escurecer(tela, 110)
        caindo = 0
        if self.tem_peca:
            caindo = 230 * max(0, 1 - max(0, self.tempo - 40) / 60) ** 2
        galo.desenhar(tela, 290, 58, self.pecas, round(caindo))
        d = self.dados
        escrever(tela, d["nome"], (MEIO, 24), 2, AMARELO)
        linhas = [(f"Lixo recolhido {d['coletados']}/{d['total']}", BRANCO),
                  (f"Limpeza {d['limpeza']}%  +{d['bonus_limpeza']}", VERDE),
                  (f"Vidas {d['vidas']}  +{d['bonus_vidas']}", ROSA),
                  (f"Moedas {self.partida.moedas}", AMARELO)]
        for i, (frase, cor) in enumerate(linhas):
            if self.tempo > 12 * i:
                escrever(tela, frase, (28, 74 + i * 20), 1, cor, "esquerda")
        escrever(tela, "Total", (28, 170), 1, BRANCO, "esquerda")
        escrever(tela, f"{self.partida.pontos:06d}", (28, 192), 3, BRANCO, "esquerda")
        if not self.tem_peca:
            escrever(tela, "O Rei do Lixo está com", (370, 44), 1, VERMELHO)
            escrever(tela, "a última peça!", (370, 56), 1, VERMELHO)
        elif self.tempo > 100:
            nome = galo.NOMES[galo.PECAS[self.pecas - 1]]
            escrever(tela, "Você ganhou " + nome + "!", (MEIO, 48), 1, BRANCO)
        self.efeitos.desenhar(tela)
        escrever(tela, "Enter para continuar", (MEIO, 254), 1, AMARELO)


class Loja(Tela):
    """Barraca de armas, antes da luta final."""

    def __init__(self, partida, fundo):
        super().__init__(partida)
        self.fundo = fundo
        self.areas = {nome: pygame.Rect(18 + i * 113, 62, 104, 132) for i, nome in enumerate(ARMAS)}

    def entrar(self):
        super().entrar()
        self.marcada = self.partida.arma
        self.recado, self.tempo_recado = "", 0

    def tratar_evento(self, evento):
        nomes = list(ARMAS)
        if evento.type == pygame.KEYDOWN:
            passo = {pygame.K_LEFT: -1, pygame.K_a: -1, pygame.K_RIGHT: 1, pygame.K_d: 1}.get(evento.key)
            if passo:
                self.marcada = nomes[(nomes.index(self.marcada) + passo) % len(nomes)]
                sons.tocar("passo")
            elif evento.key in CONFIRMAR and self.tempo > 15:
                return self.escolher()
        elif evento.type in (pygame.MOUSEMOTION, pygame.MOUSEBUTTONDOWN):
            for nome, area in self.areas.items():
                if area.collidepoint(evento.pos):
                    self.marcada = nome
                    if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
                        return self.escolher()
        return None

    def escolher(self):
        """Compra a arma, se ainda não tem, e vai para a luta com ela."""
        partida, preco = self.partida, ARMAS[self.marcada]["preco"]
        if self.marcada not in partida.armas:
            if partida.moedas < preco:
                falta = preco - partida.moedas
                self.recado = f"Falta{'m' if falta > 1 else ''} {falta} moeda{'s' if falta > 1 else ''}"
                self.tempo_recado = 100
                sons.tocar("negado")
                return None
            partida.moedas -= preco
            partida.armas.append(self.marcada)
            sons.tocar("compra")
        partida.arma = self.marcada
        partida.salvar()
        return "luta"

    def atualizar(self):
        super().atualizar()
        self.tempo_recado = max(0, self.tempo_recado - 1)

    def desenhar(self, tela):
        self.fundo.desenhar(tela, 165)
        escrever(tela, "Escolha sua arma", (MEIO, 28), 2, AMARELO)
        painel_moedas(tela, self.partida.moedas, 10, 8)
        for nome, area in self.areas.items():
            arma, marcada = ARMAS[nome], nome == self.marcada
            tenho = nome in self.partida.armas
            posso = tenho or self.partida.moedas >= arma["preco"]
            caixa(tela, area, (AZUL if posso else (60, 52, 78)), AMARELO if marcada else CINZA)
            quadros, _ = cortar("arma_" + nome, 40)     # só a marcada se mexe
            imagem = pygame.transform.scale(quadros[self.tempo // 6 % len(quadros) if marcada else 2], (80, 64))
            pulo = round(3 * math.sin(self.tempo / 8)) if marcada else 0
            tela.blit(imagem, (area.centerx - 40, area.y + 10 + pulo))
            palavras = arma["nome"].split(" ", 1)
            for i, palavra in enumerate(palavras):
                escrever(tela, palavra, (area.centerx, area.y + 84 + i * 12), 1,
                         AMARELO if marcada else BRANCO)
            if tenho:
                escrever(tela, "Sua" if arma["preco"] else "Grátis", (area.centerx, area.bottom - 14), 1, VERDE)
            else:
                tela.blit(cortar("moeda", 14)[0][0], (area.centerx - 18, area.bottom - 21))
                escrever(tela, str(arma["preco"]), (area.centerx + 8, area.bottom - 14), 1,
                         BRANCO if posso else VERMELHO)
        if self.tempo_recado:
            escrever(tela, self.recado, (MEIO, 212), 1, VERMELHO)
        else:
            escrever(tela, ARMAS[self.marcada]["frase"], (MEIO, 212), 1, BRANCO)
        escrever(tela, "Setas escolhem. Enter vai para a luta.", (MEIO, 244), 1, AMARELO)


class Luta(ComPausa):
    musica = "chefe"

    def entrar(self):
        super().entrar()
        self.luta = LutaFinal(self.partida)

    def jogador(self):
        return self.luta.jogador

    def atualizar(self):
        if self.pausado:
            return None
        super().atualizar()
        self.luta.atualizar()
        if self.luta.jogador.vidas <= 0 and not self.luta.fim:
            return "derrota"
        if self.luta.terminou:
            self.partida.pontos = self.luta.pontos
            return "final"
        return None

    def desenhar(self, tela):
        self.luta.desenhar(tela)
        painel_vidas(tela, self.luta.jogador.vidas, VIDAS_NA_LUTA)
        painel_sombrinhas(tela, self.luta.sombrinha, 20)
        painel_pontos(tela, self.luta.pontos)
        self.desenhar_pausa(tela)


class Derrota(Tela):
    musica = None

    def __init__(self, partida, fundo):
        super().__init__(partida)
        self.fundo = fundo
        self.botoes = ListaDeBotoes([("tentar", "Tentar de novo"), ("menu", "Menu")], (MEIO, 176))

    def entrar(self):
        super().entrar()
        sons.tocar("derrota")

    def tratar_evento(self, evento):
        escolha = self.botoes.tratar_evento(evento) if self.tempo > 20 else None
        if escolha == "tentar":
            return "loja" if self.partida.no_chefe else "jogo"
        return escolha

    def desenhar(self, tela):
        self.fundo.desenhar(tela, 190)
        escrever(tela, "Não foi dessa vez", (MEIO, 48), 3, VERMELHO)
        desenhar_personagem(tela, sons.opcoes["personagem"], "triste", self.tempo, MEIO - 6, 146, escala=2)
        self.botoes.desenhar(tela)
        dica = ("Suas armas e moedas continuam com você." if self.partida.no_chefe
                else "Você recomeça desta mesma fase.")
        escrever(tela, dica, (MEIO, 236), 1, BRANCO)


class Final(Tela):
    """O Galo completo surge na ponte, com frevo e fogos, enquanto o sol nasce."""
    musica = "final"

    def entrar(self):
        super().entrar()
        self.cenario = Cenario("ponte", LARGURA)
        self.efeitos = Efeitos()
        partida = self.partida
        self.pontos = partida.pontos
        self.novo_recorde = partida.pontos > partida.recorde
        partida.recorde = max(partida.recorde, partida.pontos)
        partida.nova()                      # o próximo jogo começa do zero
        partida.salvar()
        sons.tocar("vitoria")

    def tratar_evento(self, evento):
        return "menu" if confirmou(evento) and self.tempo > 260 else None

    def atualizar(self):
        super().atualizar()
        self.efeitos.atualizar()
        if self.tempo == 210:
            sons.tocar("encaixe")
            self.efeitos.estouro((MEIO, 60), quantas=40, forca=3.6)
        if self.tempo > 210 and self.tempo % 34 == 0:       # fogos
            x = 40 + self.tempo * 37 % 400
            self.efeitos.estouro((x, 30 + self.tempo * 13 % 60), quantas=22, forca=2.6)

    def desenhar(self, tela):
        self.cenario.desenhar_fundo(tela, 400, 2.6 + 0.4 * min(1, self.tempo / 240))
        subindo = 190 * max(0, 1 - self.tempo / 130) ** 2       # sobe de trás da ponte
        coroa = 240 * max(0, 1 - max(0, self.tempo - 140) / 70) ** 2
        pecas = 6 if self.tempo > 140 else 5
        danca = round(3 * math.sin(self.tempo / 9)) if self.tempo > 210 else 0
        galo.desenhar(tela, MEIO - 80, 56 + round(subindo), pecas, round(coroa) if pecas == 6 else 0, danca,
                      com_sombra=False)
        self.cenario.desenhar_chao(tela, 0, ChaoInteiro)
        for x, tipo in ((36, "palhaco"), (80, "caboclo"), (350, "pirata"), (396, "ursa"), (440, "bailarina")):
            tela.blit(quadro_do_foliao(tipo, "festa", self.tempo + x), (x - 16, CHAO - 39))
        outro = "masculino" if sons.opcoes["personagem"] == "feminino" else "feminino"
        desenhar_personagem(tela, sons.opcoes["personagem"], "danca", self.tempo, 128, CHAO + 14)
        desenhar_personagem(tela, outro, "danca", self.tempo + 30, 310, CHAO + 14, True)
        self.efeitos.desenhar(tela)
        if self.tempo > 210:
            self.efeitos.confete(tela, self.tempo, 60)
            escrever(tela, "O Galo acordou!", (MEIO, 22), 3, AMARELO)
            escrever(tela, f"Pontos {self.pontos:06d}", (60, 46), 1, BRANCO)
            if self.novo_recorde:
                escrever(tela, "Novo recorde!", (420, 46), 1, VERDE)
        if self.tempo > 260:
            escrever(tela, "Enter para o menu", (MEIO, 256), 1, BRANCO)
