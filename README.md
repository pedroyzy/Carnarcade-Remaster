# 🎭 Carnarcade Remaster Mobile

A versão para celular Android do [Carnarcade Remaster](https://github.com/pedroyzy/Carnarcade-Remaster):
um jogo de plataforma em pixel art, no carnaval do Recife. Recolha o lixo, junte as peças do Galo da
Madrugada e enfrente o Rei do Lixo na Ponte Duarte Coelho.

![Uma fase do jogo](previa/fase.gif)

*Imagem da versão de computador. No celular, os botões ficam por cima, nas laterais da tela.*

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

1. Abra a aba **Actions** deste repositório e entre na última execução de **Gerar APK** que deu certo.
2. Em **Artifacts**, baixe `carnarcade-apk` (é preciso estar conectado ao GitHub) e abra o `.zip`.
3. Passe o `.apk` para o celular e toque nele.
4. O Android vai pedir permissão para instalar aplicativos de fora da loja.

Funciona a partir do Android 5.0.

## 💻 Como testar no computador

O mouse faz o papel do dedo, e o teclado também funciona.

```
pip install pygame==2.6.1
python main.py
```

Para rodar os testes, que jogam as seis fases e a luta final com toques simulados:

```
python testes/testar.py
```

## 🔧 Como o APK é feito

A cada mudança no código, o GitHub testa o jogo e gera o APK com o
[Buildozer](https://github.com/kivy/buildozer). A receita está em `.github/workflows/apk.yml` e as
configurações do aplicativo, em `buildozer.spec`.

| O que só existe nesta versão | Para que serve |
|---|---|
| `toque.py` | botões na tela e ajuste da largura para cada celular |
| `android/` | ícone, tela de abertura e o programa que os desenha |
| `testes/testar.py` | testes com toques simulados |

O Pygame disponível para Android é o 2.1.0. Não use no código nada que tenha chegado depois dele.
