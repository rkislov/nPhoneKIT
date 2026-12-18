Name: nphonekit
Version: 1.6.8
Release: alt1
Summary: Android device tools over ADB
License: GPL-3.0-or-later
Group: System/Configuration/Hardware
Url: https://github.com/rkislov/nPhoneKIT
Source: %name-%version.tar.gz
BuildArch: noarch
BuildRequires: rpm-build-python3 desktop-file-utils python3-module-PyQt5
Requires: python3 python3-module-PyQt5 android-tools

%description
nPhoneKIT port for managing authorized Android devices using ADB.

%prep
%setup

%install
install -d %buildroot%_datadir/nphonekit %buildroot%_bindir
install -m755 main.py %buildroot%_datadir/nphonekit/
install -m644 strings.xml favicon.ico %buildroot%_datadir/nphonekit/
ln -s ../share/nphonekit/main.py %buildroot%_bindir/nphonekit
install -Dm644 packaging/alt/nphonekit.desktop %buildroot%_desktopdir/nphonekit.desktop

%check
QT_QPA_PLATFORM=offscreen python3 test_port.py
desktop-file-validate %buildroot%_desktopdir/nphonekit.desktop
QT_QPA_PLATFORM=offscreen %buildroot%_datadir/nphonekit/main.py --smoke-test

%files
%doc LICENSE
%_datadir/nphonekit
%_bindir/nphonekit
%_desktopdir/nphonekit.desktop

%changelog
* Fri Dec 18 2026 Roman Kislov <rkislov@users.noreply.github.com> 1.6.8-alt1
- Initial desktop package.
