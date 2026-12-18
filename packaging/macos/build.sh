#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/../.."
version=1.0.0
mkdir -p build dist
QT_QPA_PLATFORM=offscreen python3 desktop/test_desktop.py
python3 -m PyInstaller --clean --noconfirm --windowed --name nPhoneKIT \
  --osx-bundle-identifier io.github.rkislov.nphonekit --add-data "$PWD/LICENSE":. \
  --specpath build --distpath build/mac desktop/nphonekit.py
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
