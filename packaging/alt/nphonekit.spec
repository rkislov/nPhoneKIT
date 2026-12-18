Name: nphonekit
Version: 1.0.0
Release: alt1
Summary: Android device diagnostics over ADB
License: GPL-3.0-or-later
Group: System/Configuration/Hardware
Url: https://github.com/rkislov/nPhoneKIT
Source: %name-%version.tar.gz
BuildArch: noarch
BuildRequires: rpm-build-python3 desktop-file-utils python3-module-PyQt5
Requires: python3 python3-module-PyQt5 android-tools

%description
Graphical tool for viewing system, battery, storage and application
information on authorized Android devices.

%prep
%setup

%install
install -Dm755 desktop/nphonekit.py %buildroot%_bindir/nphonekit
install -Dm644 packaging/alt/nphonekit.desktop %buildroot%_desktopdir/nphonekit.desktop

%check
QT_QPA_PLATFORM=offscreen python3 desktop/test_desktop.py
desktop-file-validate %buildroot%_desktopdir/nphonekit.desktop
QT_QPA_PLATFORM=offscreen %buildroot%_bindir/nphonekit --smoke-test

%files
%doc LICENSE
%_bindir/nphonekit
%_desktopdir/nphonekit.desktop

%changelog
* Fri Dec 18 2026 Roman Kislov <rkislov@users.noreply.github.com> 1.0.0-alt1
- Initial desktop package.
