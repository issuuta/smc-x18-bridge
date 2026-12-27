#!/bin/bash
# XR18-MIDI-MIXER 맥용 앱 만들기 (맥에서 실행)
# 결과: dist/XR18-MIDI-MIXER(MAC) v<버전>.app — 애플 실리콘과 인텔 맥에서 함께 쓰는 앱
# 파이썬은 python.org의 universal2 설치판(3.12)이 필요하다. 다른 파이썬이면 만든 맥과 같은 종류에서만 열린다.
set -euo pipefail
cd "$(dirname "$0")"
SRC="XR18-MIDI-MIXER(MAC).py"
VER=$(sed -n 's/^APP_VERSION = "\([0-9.]*\)".*$/\1/p' "$SRC")
[ -n "$VER" ] || { echo "버전을 읽지 못함"; exit 1; }
PY="${PYTHON:-/Library/Frameworks/Python.framework/Versions/3.12/bin/python3.12}"
ARCH=universal2
"$PY" -c 'import sysconfig,sys; sys.exit("universal2" not in sysconfig.get_platform())' || ARCH=$(uname -m)
"$PY" -m venv .venv
P=".venv/bin/python"
"$P" -m pip install -q --disable-pip-version-check -r requirements-mac.txt
rm -rf build dist wheels
if [ "$ARCH" = universal2 ]; then
  # python-rtmidi는 두 종류 맥용 파일이 따로 나와 있어서 하나로 합친다
  "$P" -m pip install -q --disable-pip-version-check delocate==0.13.0
  for a in macosx_11_0_arm64 macosx_10_9_x86_64; do
    "$P" -m pip download -q --disable-pip-version-check --no-deps --only-binary=:all: --python-version 3.12 --implementation cp \
      --platform "$a" -d wheels python-rtmidi==1.5.8
  done
  .venv/bin/delocate-merge -w wheels/both wheels/*arm64.whl wheels/*x86_64.whl
  "$P" -m pip install -q --disable-pip-version-check --force-reinstall --no-deps wheels/both/*.whl
fi
cp -f "$SRC" app.py
"$P" -m PyInstaller --noconfirm --clean --log-level WARN --windowed --target-arch "$ARCH" --name "XR18-MIDI-MIXER" \
  --icon ../assets/SMC-X18.icns --add-data "../assets/SMC-X18.png:." \
  --osx-bundle-identifier io.github.issuuta.smcx18 \
  --hidden-import mido.backends.rtmidi --hidden-import rtmidi --collect-submodules pythonosc \
  --collect-all bleak --hidden-import CoreBluetooth --hidden-import AppKit --hidden-import Foundation \
  --hidden-import Quartz --hidden-import ApplicationServices --hidden-import HIServices --hidden-import objc app.py
rm -f app.py ./*.spec
APP="dist/XR18-MIDI-MIXER(MAC) v$VER.app"
mv "dist/XR18-MIDI-MIXER.app" "$APP"
rm -rf "dist/XR18-MIDI-MIXER" build wheels
"$P" - "$APP" "$VER" <<'PYEND'
import os, plistlib, sys
app, ver = sys.argv[1:]
p = app + "/Contents/Info.plist"
d = plistlib.load(open(p, "rb"))
text = {"en": {"NSBluetoothAlwaysUsageDescription": "Used to connect to the SMC-Mixer over Bluetooth and to read its battery level.",
               "NSLocalNetworkUsageDescription": "Used to find and control your X18/XR18 mixer on the same network."},
        "ko": {"NSBluetoothAlwaysUsageDescription": "SMC-Mixer와 블루투스로 연결하고 배터리 잔량을 읽는 데 씁니다.",
               "NSLocalNetworkUsageDescription": "같은 네트워크에 있는 X18/XR18 믹서를 찾고 조작하는 데 씁니다."}}
d.update(CFBundleName="XR18-MIDI-MIXER", CFBundleDisplayName="XR18-MIDI-MIXER(MAC)", CFBundleShortVersionString=ver, CFBundleVersion=ver,
         CFBundleDevelopmentRegion="en", CFBundleLocalizations=["en", "ko"], LSMinimumSystemVersion="11.0",
         LSApplicationCategoryType="public.app-category.music", NSHumanReadableCopyright="© 2026 issuuta · MIT", **text["en"])
plistlib.dump(d, open(p, "wb"))
for lang, t in text.items():
    os.makedirs(f"{app}/Contents/Resources/{lang}.lproj", exist_ok=True)
    with open(f"{app}/Contents/Resources/{lang}.lproj/InfoPlist.strings", "w", encoding="utf-8") as f:
        f.writelines(f'"{k}" = "{v}";\n' for k, v in t.items())
PYEND
if [ "$ARCH" = universal2 ]; then      # 들어 있는 파일이 모두 두 종류 맥용인지
  bad=$(find "$APP" -type f \( -perm +111 -o -name '*.so' -o -name '*.dylib' \) -print0 | xargs -0 file | grep "Mach-O" | grep -v "for architecture" | grep -v "universal binary" || true)
  [ -z "$bad" ] || { echo "한쪽 맥에서만 되는 파일이 있음:"; echo "$bad"; exit 1; }
fi
codesign --force --deep -s - "$APP"        # 개발자 인증서가 없는 임시 서명
codesign --verify --deep --strict "$APP"
echo "[완료] $PWD/$APP ($ARCH)"
