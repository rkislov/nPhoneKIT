#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/../.."
top=$(rpm --eval '%_topdir')
name=nphonekit-1.0.0
mkdir -p "$top"/{BUILD,SOURCES,SPECS,RPMS,SRPMS}
tar -czf "$top/SOURCES/$name.tar.gz" --transform="s,^,$name/," \
    LICENSE desktop/nphonekit.py desktop/test_desktop.py packaging/alt/nphonekit.desktop
rpmbuild -ba packaging/alt/nphonekit.spec
