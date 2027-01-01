# 🎭 Carnarcade para celular

A versão para celular Android do [Carnarcade](../README.md): um jogo de plataforma em pixel art, no carnaval do Recife. Recolha o lixo, junte as peças do Galo da
Madrugada e enfrente o Ratão na Ponte Duarte Coelho.

![O jogo no celular, com os botões na tela](../previa/versao-celular.gif)

## 🎮 Controles

| Botão na tela | O que faz |
|---|---|
| Setas azuis, à esquerda | andar |
| Seta verde, à direita | pular |
| Sombrinha vermelha, à direita | bater; na luta final vira uma estrela e usa a arma |
| Sombrinha roxa, à direita | arremessar a sombrinha: 5 por fase, uma a cada 2,5 segundos |
| Pausa, no canto | pausar |
| Voltar do Android | pausar ou voltar ao menu |

Dá para andar, pular e atacar ao mesmo tempo. Se chegar uma ligação, o jogo pausa sozinho.

## 📱 Como instalar

1. Baixe o [aplicativo do Carnarcade](https://github.com/pedroyzy/Carnarcade-Remaster/raw/aplicativo/Carnarcade-1.2.apk) (37 MB).
2. Toque no arquivo e aceite instalar um aplicativo de fora da loja.

Funciona a partir do Android 5.0.

## 💻 Como testar no computador

O mouse faz o papel do dedo, e o teclado também funciona.

```
cd mobile
pip install pygame==2.6.1
python main.py
```

Para rodar os testes, que jogam as seis fases e a luta final com toques simulados:

```
python testes/testar.py
```

## 🔧 Como o APK é feito

A cada mudança no código, o GitHub testa o jogo e gera o APK com o
[Buildozer](https://github.com/kivy/buildozer). A receita está em `.github/workflows/apk.yml`, na raiz do repositório, e as
configurações do aplicativo, em `buildozer.spec`.

| O que só existe nesta versão | Para que serve |
|---|---|
| `toque.py` | botões na tela e ajuste da largura para cada celular |
| `android/` | ícone, tela de abertura e o programa que os desenha |
| `testes/testar.py` | testes com toques simulados |

O Pygame disponível para Android é o 2.1.0. Não use no código nada que tenha chegado depois dele.
