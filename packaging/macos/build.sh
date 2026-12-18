#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/../.."
version=1.6.8.1
mkdir -p build dist
QT_QPA_PLATFORM=offscreen python3 test_port.py
python3 -m PyInstaller --clean --noconfirm --windowed --name nPhoneKIT \
  --osx-bundle-identifier io.github.rkislov.nphonekit --add-data "$PWD/LICENSE":. \
  --add-data "$PWD/addons/device.json":addons --add-data "$PWD/strings.xml":. --add-data "$PWD/favicon.ico":. --specpath build --distpath build/mac main.py
app=build/mac/nPhoneKIT.app
for key in CFBundleShortVersionString CFBundleVersion; do
  plutil -replace "$key" -string "$version" "$app/Contents/Info.plist"
done
codesign --force --sign - "$app"
codesign --verify --deep --strict "$app"
"$app/Contents/MacOS/nPhoneKIT" --smoke-test
pkgbuild --component "$app" --install-location /Applications \
  --identifier io.github.rkislov.nphonekit --version "$version" \
  "dist/nPhoneKIT-$version-macos-$(uname -m).pkg"
