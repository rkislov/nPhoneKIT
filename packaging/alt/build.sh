#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/../.."
top=$(rpm --eval '%_topdir')
name=nphonekit-1.6.8.2
mkdir -p "$top"/{BUILD,SOURCES,SPECS,RPMS,SRPMS}
tar -czf "$top/SOURCES/$name.tar.gz" --transform="s,^,$name/," \
    LICENSE main.py npk_addons.py npk_reports.py addons/device.json examples/display.json examples/battery_report.py strings.xml favicon.ico test_port.py packaging/alt/nphonekit.desktop
rpmbuild -ba packaging/alt/nphonekit.spec
