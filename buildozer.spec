[app]
title = Digimon World 1 Evolucion
package.name = dw1evolucion
package.domain = org.dwevo
source.dir = .
source.include_exts = py,png,jpg,kv,atlas
source.exclude_dirs = .github, bin, sprites
version = 1.0
requirements = python3,kivy==2.3.0,openssl
orientation = portrait
fullscreen = 0
icon.filename = %(source.dir)s/icon.png

android.permissions = INTERNET
android.api = 33
android.minapi = 21
android.archs = arm64-v8a, armeabi-v7a
android.accept_sdk_license = True
android.allow_backup = True

[buildozer]
log_level = 2
warn_on_root = 1
