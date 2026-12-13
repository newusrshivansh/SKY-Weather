[app]

title = SKY Weather
package.name = skyweather
package.domain = com.skyweather

source.dir = .
source.include_exts = py,png,jpg,jpeg,kv,atlas
source.include_patterns = sky-icon.png
source.exclude_dirs = .git,.github,__pycache__,.venv,bin

version = 1.0.1

requirements = python3,kivy,certifi

orientation = portrait
fullscreen = 0

android.permissions = INTERNET
android.api = 36
android.minapi = 24
android.ndk = 27c
android.archs = arm64-v8a, armeabi-v7a
android.accept_sdk_license = True
android.allow_backup = False
icon.filename = %(source.dir)s/sky-icon.png

p4a.branch = develop

[buildozer]

log_level = 2
warn_on_root = 1
