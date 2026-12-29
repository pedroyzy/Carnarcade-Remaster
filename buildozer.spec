[app]
title = Carnarcade
package.name = carnarcade
package.domain = br.carnarcade
version = 1.1

source.dir = .
source.include_exts = py,png,wav
source.exclude_dirs = testes,android,ferramentas,previa,bin,.github,.buildozer

# Versoes presas de proposito: o Pygame do Android e o 2.1.0, que combina com o Python 3.10
requirements = python3==3.10.10,hostpython3==3.10.10,pygame==2.1.0
p4a.branch = v2023.09.16

orientation = landscape
fullscreen = 1
icon.filename = %(source.dir)s/android/icone.png
icon.adaptive_foreground.filename = %(source.dir)s/android/icone_frente.png
icon.adaptive_background.filename = %(source.dir)s/android/icone_fundo.png
presplash.filename = %(source.dir)s/android/abertura.png
android.presplash_color = #211830

android.api = 33
android.minapi = 21
android.ndk = 25b
android.archs = arm64-v8a, armeabi-v7a
android.accept_sdk_license = True
android.allow_backup = True

[buildozer]
log_level = 2
warn_on_root = 0
