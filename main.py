#!/usr/bin/python3
#
#             ███████████  █████                                   █████   ████ █████ ███████████
#            ░░███░░░░░███░░███                                   ░░███   ███░ ░░███ ░█░░░███░░░█
#  ████████   ░███    ░███ ░███████    ██████  ████████    ██████  ░███  ███    ░███ ░   ░███  ░ 
# ░░███░░███  ░██████████  ░███░░███  ███░░███░░███░░███  ███░░███ ░███████     ░███     ░███    
#  ░███ ░███  ░███░░░░░░   ░███ ░███ ░███ ░███ ░███ ░███ ░███████  ░███░░███    ░███     ░███    
#  ░███ ░███  ░███         ░███ ░███ ░███ ░███ ░███ ░███ ░███░░░   ░███ ░░███   ░███     ░███    
#  ████ █████ █████        ████ █████░░██████  ████ █████░░██████  █████ ░░████ █████    █████   
# ░░░░ ░░░░░ ░░░░░        ░░░░ ░░░░░  ░░░░░░  ░░░░ ░░░░░  ░░░░░░  ░░░░░   ░░░░ ░░░░░    ░░░░░    
#

# macOS and ALT Linux port of nPhoneKIT 1.6.8
import html
import json
import os
import re
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET
from functools import partial
from pathlib import Path

from PyQt5 import QtCore, QtGui, QtWidgets
from PyQt5.QtGui import QFont

import npk_addons

VERSION = "1.6.8.1"
# This program is free software: you can redistribute it and/or modify it 
# under the terms of the GNU General Public License as published by the Free Software Foundation, 
# either version 3 of the License, or any later version.

# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of 
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. 
# See the LICENSE (included in the nPhoneKIT source) for more details.

def load_strings(xml_path): 
    tree = ET.parse(xml_path)
    root = tree.getroot()
    return {
        elem.attrib['name']: elem.text.replace('\\n', '\n') if elem.text else ''
        for elem in root.findall('string')
    }


RESOURCES = Path(__file__).resolve().parent
strings = load_strings(RESOURCES / "strings.xml")
if sys.platform == "darwin":
    config_dir = Path.home() / "Library/Application Support"
else:
    config_dir = Path(os.getenv("XDG_CONFIG_HOME") or Path.home() / ".config")
SETTINGS_PATH = config_dir / "nPhoneKIT/settings.json"


ADDON_DIRS = (RESOURCES / "addons", SETTINGS_PATH.parent / "addons")


def load_settings():
    try:
        data = json.loads(SETTINGS_PATH.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def save_settings(settings):
    SETTINGS_PATH.parent.mkdir(parents=True, exist_ok=True)
    file = QtCore.QSaveFile(str(SETTINGS_PATH))
    data = json.dumps(settings, indent=2).encode()
    if not file.open(QtCore.QIODevice.WriteOnly) or file.write(data) != len(data) or not file.commit():
        raise OSError(file.errorString())


def adb(*args):
    paths = [os.getenv("PATH"), "/opt/homebrew/bin", "/usr/local/bin",
             str(Path.home() / "Library/Android/sdk/platform-tools"),
             str(Path.home() / "Android/Sdk/platform-tools")]
    exe = shutil.which("adb", path=os.pathsep.join(filter(None, paths)))
    if not exe:
        raise RuntimeError("Install Android Platform Tools (adb) first.")
    print("adb", *args)
    result = subprocess.run([exe, *args], capture_output=True, text=True,
                            errors="replace", timeout=20)
    if result.returncode:
        raise RuntimeError(result.stderr.strip() or result.stdout.strip() or "ADB failed")
    return result.stdout.strip()


def connected_device():
    serial = adb("get-serialno")
    if not serial or serial == "unknown" or adb("-s", serial, "get-state") != "device":
        raise RuntimeError("Connect one phone and authorize USB debugging.")
    return partial(adb, "-s", serial)


def verinfo(device):
    for prop in ("ro.product.manufacturer", "ro.product.model", "ro.build.display.id",
                 "ro.build.version.release", "ro.build.version.security_patch",
                 "gsm.version.baseband", "ro.bootloader"):
        print(prop, "=", device("shell", "getprop", prop))


def bloatRemove(device, packages):
    if device("shell", "getprop", "ro.product.manufacturer").lower() != "samsung":
        raise RuntimeError("Remove Bloatware requires a Samsung phone.")
    for package in packages:
        if package not in SAMSUNG_PACKAGES:
            raise ValueError("Unknown package")
        print(package, device("shell", "pm", "uninstall", "--user", "0", package))


def setFakeBatteryPercent(device, level):
    if type(level) is not int or not 0 <= level <= 100:
        raise ValueError("Invalid battery percentage")
    print(device("shell", "dumpsys", "battery", "set", "level", str(level)) or " OK")


def resetBatteryPercent(device):
    print(device("shell", "dumpsys", "battery", "reset") or " OK")


SAMSUNG_PACKAGES = [
        # Samsung default bloatware
        "com.microsoft.office.outlook",
        "com.samsung.android.bixby.ondevice.frfr",
        "com.google.android.apps.photos",
        "com.sec.android.app.sbrowser",
        "com.samsung.android.calendar",
        "com.samsung.android.app.reminder",
        "com.google.android.apps.youtube.music",
        "com.sec.android.app.shealth",
        "com.samsung.android.nmt.apps.t2t.languagepack.enfr",
        "com.sec.android.app.popupcalculator",
        "com.booking.aidprovider",
        "com.samsung.SMT.lang_en_us_l03",
        "com.samsung.android.bixby.ondevice.enus",
        "com.google.android.apps.docs",
        "com.samsung.android.arzone",
        "com.samsung.android.voc",
        "com.samsung.android.app.tips",
        "com.sec.android.app.clockpackage",
        "com.samsung.android.app.find",
        "com.samsung.android.app.notes",
        "com.amazon.appmanager",
        "com.google.android.videos",
        "com.sec.android.app.voicenote",
        "com.amazon.mShop.android.shopping",
        "com.facebook.katana",
        "com.samsung.sree",
        "com.samsung.android.app.spage",
        "com.samsung.android.oneconnect",
        "com.samsung.android.game.gamehome",
        "com.samsung.SMT.lang_fr_fr_l01",
        "com.microsoft.office.officehubrow",
        "com.samsung.android.spay",
        "com.samsung.android.app.watchmanager",
        "com.samsung.android.tvplus",
        "com.sec.android.app.kidshome",
        "com.booking",
        # Verizon bloatware
        "com.verizon.appmanager",
        "com.vzwnavigator",
        "com.vzw.syncservice",
        "com.verizon.syncservice",
        "com.verizon.login",
        "com.vzw.voicemail",
        "com.vzw.nflmobile",
        "com.vzw.familybase",
        "com.vzw.familylocator",
        # AT&T bloatware
        "com.att.devicehelp",
        "com.att.addressbooksync",
        "com.dti.att",
        "com.dti.folderlauncher",
        "com.myatt.mobile",
        # T-Mobile bloatware
        "com.tmobile.nameid",
        "com.tmobile.visualvm",
        "com.tmobile.account",
        "com.tmobile.appmanager",
        "com.tmobile.appselector",
        "com.tmobile.pr.mytmobile",
        "com.tmobile.echolocate",
        "com.ironsrc.aura.tmo",
        "com.tmobile.pr.adapt"
    ]


# ------------ theme & assets helpers ------------
ACCENT = "#7C4DFF"        # deep purple accent (material-ish)
ACCENT_HOVER = "#5E35B1"
SURFACE = "#121212"
SURFACE_2 = "#1E1E1E"
TEXT = "#EAEAEA"
TEXT_DIM = "#B9B9B9"
OK_COLOR = "#35D07F"
FAIL_COLOR = "#FF6B6B"


def _find_logo():
    return str(RESOURCES / "favicon.ico")

def _material_qss(dark=True, hacker=False):
    #base_font = "JetBrains Mono" if hacker else "Inter, 'Segoe UI', Roboto, Helvetica, Arial"
    base_font = "'Fira Sans', 'JetBrains Mono', 'Segoe UI', 'Ubuntu', sans-serif"
    mono_font = "JetBrains Mono" if hacker else "Fira Code, Consolas, 'Courier New'"
    if dark:
        return f"""
        * {{
            font-family: {base_font};
            color: {TEXT};
        }}
        QMainWindow {{
            background: {SURFACE};
        }}
        QToolTip {{
            background: #FFD54F;            /* warm yellow */
            color: #111111;                 /* readable text */
            border: 1px solid #E6B800;      /* subtle darker yellow border */
            padding: 6px 10px;
            border-radius: 8px;
            font-weight: 600;
            font-family: "Noto Color Emoji", Inter, 'Segoe UI', Roboto, Helvetica, Arial;
        }}
        QPushButton {{
            background: {SURFACE_2};
            border: 1px solid #2A2A2A;
            padding: 10px 14px;
            border-radius: 10px;
        }}
        QPushButton:hover {{ background: #262626; border-color: #333; }}
        QPushButton:pressed {{ background: {ACCENT}; color: white; }}
        QTabWidget::pane {{
            border: 1px solid #2A2A2A; border-radius: 12px; background: {SURFACE_2};
        }}
        QTabBar::tab {{
            background: transparent; color: {TEXT_DIM};
            padding: 10px 18px; margin: 6px; border-radius: 10px;
        }}
        QTabBar::tab:hover {{ background: #262626; color: {TEXT}; }}
        QTabBar::tab:selected {{ background: {ACCENT}; color: white; }}
        QFrame#Header {{
            background: qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 {ACCENT}, stop:1 {ACCENT_HOVER});
            border-bottom-left-radius: 0px; border-bottom-right-radius: 0px;
        }}
        QLabel#AppTitle {{ color: white; font-size: 22px; font-weight: 700; }}
        QPlainTextEdit, QTextEdit {{
            background: #0E0E0E; border: 1px solid #2A2A2A; border-radius: 12px; padding: 10px;
            font-family: {mono_font}; font-size: 13px;
        }}
        QProgressBar {{
            border: 1px solid #2A2A2A; border-radius: 8px;
            background: #0E0E0E; text-align: center; color: {TEXT_DIM};
        }}
        QProgressBar::chunk {{ background: {ACCENT}; border-radius: 8px; }}
        QCheckBox::indicator {{
            width: 36px; height: 20px; border-radius: 10px; background: #2A2A2A;
        }}
        QCheckBox::indicator:checked {{ background: {ACCENT}; }}
        QCheckBox::indicator::handle {{
            width: 16px; height: 16px; margin: 2px; border-radius: 8px; background: #B0B0B0;
        }}
        QSplitter::handle {{ background: #1A1A1A; width: 6px; }}
        QPushButton {{
            font-family: 'Fira Sans', 'Segoe UI', 'Ubuntu', 'Inter', 'Noto Color Emoji', sans-serif;
            font-size: 13.5px;
            font-weight: 600;
            padding: 6px 10px;
            min-height: 36px;
            border-radius: 8px;
        }}
        """
    else:
        # light mode (kept simple)
        return f"""
        * {{ color: #1A1A1A; font-family: {base_font}; }}
        QMainWindow {{ background: #FAFAFA; }}
        QToolTip {{
            background: #FFEB3B;            /* bright yellow for light theme */
            color: #111111;
            border: 1px solid #E6B800;
            padding: 6px 10px;
            border-radius: 8px;
            font-weight: 600;
            font-family: "Noto Color Emoji", Inter, 'Segoe UI', Roboto, Helvetica, Arial;
        }}
        QPushButton {{
            background: #FFFFFF; border: 1px solid #E0E0E0; padding: 10px 14px; border-radius: 10px;
        }}
        QPushButton:hover {{ background: #F2F2F2; }}
        QPushButton:pressed {{ background: {ACCENT}; color: white; }}
        QTabWidget::pane {{ border: 1px solid #E0E0E0; border-radius: 12px; background: #FFFFFF; }}
        QTabBar::tab {{
            background: transparent; color: #666;
            padding: 10px 18px; margin: 6px; border-radius: 10px;
        }}
        QTabBar::tab:hover {{ background: #F2F2F2; color: #222; }}
        QTabBar::tab:selected {{ background: {ACCENT}; color: white; }}
        QFrame#Header {{
            background: qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 {ACCENT}, stop:1 {ACCENT_HOVER});
        }}
        QLabel#AppTitle {{ color: white; font-size: 22px; font-weight: 700; }}
        QPlainTextEdit, QTextEdit {{
            background: #FFFFFF; border: 1px solid #E0E0E0; border-radius: 12px; padding: 10px;
            font-family: {mono_font}; font-size: 13px; color: #222;
        }}
        QProgressBar {{
            border: 1px solid #E0E0E0; border-radius: 8px; background: #FFF; text-align: center; color: #555;
        }}
        QProgressBar::chunk {{ background: {ACCENT}; border-radius: 8px; }}
        QCheckBox::indicator {{
            width: 36px; height: 20px; border-radius: 10px; background: #DDD;
        }}
        QCheckBox::indicator:checked {{ background: {ACCENT}; }}
        QCheckBox::indicator::handle {{
            width: 16px; height: 16px; margin: 2px; border-radius: 8px; background: #FFF;
        }}
        QSplitter::handle {{ background: #EEE; width: 6px; }}
        QPushButton {{
            font-family: "Noto Color Emoji";
        }}
        """

# ------------ busy spinner overlay ------------
class BusyOverlay(QtWidgets.QWidget):
    def __init__(self, parent=None, text="Working…"):
        super().__init__(parent)
        self.setAttribute(QtCore.Qt.WA_TransparentForMouseEvents, False)
        self.setWindowFlags(QtCore.Qt.FramelessWindowHint | QtCore.Qt.SubWindow)
        self._angle = 0
        self._timer = QtCore.QTimer(self)
        self._timer.timeout.connect(self._tick)
        self._label = QtWidgets.QLabel(text, self)
        self._label.setStyleSheet(f"color:{TEXT}; font-size:14px;")
        self.hide()

    def _tick(self):
        self._angle = (self._angle + 8) % 360
        self.update()

    def start(self):
        self.setGeometry(self.parent().rect())
        self.show()
        self.raise_()
        self._timer.start(16)

    def stop(self):
        self._timer.stop()
        self.hide()

    def resizeEvent(self, e):
        self.setGeometry(self.parent().rect())
        self._label.adjustSize()
        self._label.move(self.width()//2 - self._label.width()//2, self.height()//2 + 26)
        super().resizeEvent(e)

    def paintEvent(self, e):
        p = QtGui.QPainter(self)
        p.setRenderHint(QtGui.QPainter.Antialiasing)
        # dim background
        p.fillRect(self.rect(), QtGui.QColor(0,0,0,120))
        # spinner donut
        radius = 22
        center = QtCore.QPoint(self.width()//2, self.height()//2 - 8)
        pen = QtGui.QPen(QtGui.QColor(255,255,255,220), 3)
        p.setPen(pen)
        # draw faint ring
        p.setOpacity(0.2); p.drawEllipse(center, radius, radius)
        # draw rotating arc
        p.setOpacity(1.0)
        p.save()
        p.translate(center)
        p.rotate(self._angle)
        rect = QtCore.QRectF(-radius, -radius, radius*2, radius*2)
        p.drawArc(rect, 0, 110*16)  # 110 degrees
        p.restore()

# ------------ worker to run blocking functions off UI thread ------------
class WorkerSignals(QtCore.QObject):
    finished = QtCore.pyqtSignal()
    error = QtCore.pyqtSignal(str)

class Worker(QtCore.QRunnable):
    def __init__(self, fn, *args, **kwargs):
        super().__init__()
        self.fn = fn
        self.args = args
        self.kwargs = kwargs
        self.signals = WorkerSignals()
        self.setAutoDelete(True)

    @QtCore.pyqtSlot()
    def run(self):
        try:
            self.fn(*self.args, **self.kwargs)
        except Exception as e:
            self.signals.error.emit(str(e))
        finally:
            self.signals.finished.emit()

class QtRedirectText(QtCore.QObject):
    new_text = QtCore.pyqtSignal(str)
    def __init__(self, widget):
        super().__init__()
        self.widget = widget
        self.pattern = re.compile(r"( FAIL| OK)")
        self.new_text.connect(self._append)

    def write(self, s: str):
        # ensure on gui thread
        self.new_text.emit(s)

    def flush(self):  # required for file-like
        pass

    def _append(self, s: str):
        s = html.escape(s)
        def _esc(x): return QtGui.QTextDocument().toPlainText() if False else x  # no-op fast path
        parts = []
        last = 0
        for m in self.pattern.finditer(s):
            parts.append(QtGui.QTextDocument().toPlainText() if False else s[last:m.start()])
            token = m.group(1).strip()
            color = OK_COLOR if token == "OK" else FAIL_COLOR
            parts.append(f'<span style="color:{color}; font-weight:700;"> {token}</span>')
            last = m.end()
        parts.append(s[last:])
        markup = "".join(parts).replace("\n", "<br>")
        self.widget.moveCursor(QtGui.QTextCursor.End)
        self.widget.insertHtml(markup)
        self.widget.moveCursor(QtGui.QTextCursor.End)

# ------------ settings dialog ------------
class SettingsDialog(QtWidgets.QDialog):
    def __init__(self, parent=None, settings=None):
        super().__init__(parent)
        self.setWindowTitle(strings.get('settingsMenuTitleText','Settings'))
        self.setModal(True)
        self.resize(520, 380)

        self.settings = dict(settings or {})

        self.setStyleSheet("""
            QDialog {
                background-color: #000000;
            }
            QCheckBox {
                color: white;
            }
            QCheckBox::indicator {
                width: 18px;
                height: 18px;
                border: 2px solid #888;
                border-radius: 4px;
                background: black;
            }
            QCheckBox::indicator:checked {
                background: #4CAF50;
                border: 2px solid #4CAF50;
            }
        """)

        

        # main toggles

        main_keys = ["dark_theme", "hacker_font", "slower_animations"]
        self.settings.setdefault("dark_theme", True)
        layout = QtWidgets.QVBoxLayout(self)

        # logo row
        logo = self._logo_widget()
        layout.addWidget(logo)

        grid = QtWidgets.QGridLayout()
        self.boxes = {}
        r = 0
        for k in main_keys:

            cb = QtWidgets.QCheckBox(k.replace("_", " ").title())
            cb.setChecked(bool(self.settings.get(k, False)))
            self.boxes[k] = cb
            grid.addWidget(cb, r//2, r%2)
            r += 1
        layout.addLayout(grid)
        layout.addStretch(1)
        btns = QtWidgets.QHBoxLayout()
        btnCancel = QtWidgets.QPushButton("Cancel")
        btnApply  = QtWidgets.QPushButton(strings.get('applyText','Apply'))
        btns.addStretch(1); btns.addWidget(btnCancel); btns.addWidget(btnApply)
        layout.addLayout(btns)

        btnCancel.clicked.connect(self.reject)
        btnApply.clicked.connect(self._apply)

    def _apply(self):
        for k, cb in self.boxes.items():
            self.settings[k] = bool(cb.isChecked())
        try:
            save_settings(self.settings)
        except OSError as error:
            QtWidgets.QMessageBox.warning(self, "Settings", str(error))
            return
        self.accept()

    def _logo_widget(self):
        w = QtWidgets.QFrame()
        h = QtWidgets.QHBoxLayout(w)
        pic = QtWidgets.QLabel()
        pic.setFixedSize(40,40)
        pth = _find_logo()
        if pth:
            pm = QtGui.QPixmap(pth).scaled(40,40, QtCore.Qt.KeepAspectRatio, QtCore.Qt.SmoothTransformation)
            pic.setPixmap(pm)
        else:
            # draw placeholder gradient
            pm = QtGui.QPixmap(40,40); pm.fill(QtCore.Qt.transparent)
            qp = QtGui.QPainter(pm)
            grad = QtGui.QLinearGradient(0,0,40,40)
            grad.setColorAt(0, QtGui.QColor(124,77,255))
            grad.setColorAt(1, QtGui.QColor(3,218,198))
            qp.setBrush(grad); qp.setPen(QtCore.Qt.NoPen); qp.drawRoundedRect(0,0,40,40,8,8); qp.end()
            pic.setPixmap(pm)
        title = QtWidgets.QLabel(strings.get('settingsMenuTitleText','Settings'))
        title.setStyleSheet("font-size:18px; font-weight:700;")
        h.addWidget(pic); h.addSpacing(10); h.addWidget(title); h.addStretch(1)
        return w

# ------------ main window ------------
class MainWindow(QtWidgets.QMainWindow):
    instance = None  # for set_brand() global bridge
    
    # UI changes - Primary and Secondary button styles
    global PRIMARY_BTN_QSS
    PRIMARY_BTN_QSS = f"""
    QPushButton {{
        background: {ACCENT};
        color: white;
        border: none;
        border-radius: 10px;
        font-weight: 700;
        font-family: 'Fira Sans', 'Segoe UI', 'Ubuntu', 'Inter', 'Noto Color Emoji', sans-serif;
    }}
    QPushButton:hover {{ background: {ACCENT_HOVER}; }}
    """

    global SECONDARY_BTN_QSS
    SECONDARY_BTN_QSS = """
    QPushButton {
        background: #1E1E1E;
        border: 1px solid #2A2A2A;
        border-radius: 10px;
        font-family: 'Fira Sans', 'Segoe UI', 'Ubuntu', 'Inter', 'Noto Color Emoji', sans-serif;
    }
    QPushButton:hover {
        background: #262626;
    }
    """

    def __init__(self):
        super().__init__()
        MainWindow.instance = self

        self.setWindowTitle("nPhoneKIT")
        self.resize(QtWidgets.QApplication.primaryScreen().availableGeometry().size().boundedTo(QtCore.QSize(1550, 860)) * 0.9)
        self.pool = QtCore.QThreadPool.globalInstance()

        # theming
        self._settings = load_settings()
        self.apply_theme(self._settings.get("dark_theme", True), self._settings.get("hacker_font", False))

        # layout: splitter (left content tabs, right output console)
        splitter = QtWidgets.QSplitter()
        splitter.setOrientation(QtCore.Qt.Horizontal)
        self.setCentralWidget(splitter)

        # left: brand tabs + actions
        left = QtWidgets.QWidget(); lyt = QtWidgets.QVBoxLayout(left); lyt.setContentsMargins(16,16,16,16); lyt.setSpacing(12)
        self.tabs = QtWidgets.QTabWidget()
        # fancy round tabs
        self.tabs.setDocumentMode(True)
        self.tabs.setTabPosition(QtWidgets.QTabWidget.North)
        lyt.addWidget(self.tabs)
        splitter.addWidget(left)

        # right: header + output
        right = QtWidgets.QWidget(); rlyt = QtWidgets.QVBoxLayout(right); rlyt.setContentsMargins(0,0,12,12); rlyt.setSpacing(10)
        header = self._build_header()
        rlyt.addWidget(header)
        self.output = QtWidgets.QTextEdit()
        self.output.setReadOnly(True)
        rlyt.addWidget(self.output, 1)
        splitter.addWidget(right)

        splitter.setStretchFactor(0, 1)
        splitter.setStretchFactor(1, 1)

        # redirect stdout/stderr
        self._redirector = QtRedirectText(self.output)
        sys.stdout = self._redirector
        sys.stderr = self._redirector

        # busy overlay on whole window
        self.overlay = BusyOverlay(self)

        # tabs and buttons
        self._brand_index = {}
        self._build_brand_tabs()

        # welcome text
        print(strings.get('nPhoneKITwelcome', 'Welcome to nPhoneKIT').format(version=VERSION))
        print("macOS / ALT Linux • Connect one authorized Android device via USB.")

        # window animation
        self._fade_in()

    def showEvent(self, event):
        super().showEvent(event)
        self.centralWidget().setSizes([1, 1])  # 50/50 split AFTER window is visible

    def resizeEvent(self, e):
        super().resizeEvent(e)
        if self.overlay and self.overlay.isVisible():
            self.overlay.setGeometry(self.rect())

    # ----- UI construction helpers -----
    def _build_header(self):
        bar = QtWidgets.QFrame()
        bar.setObjectName("Header")
        hlay = QtWidgets.QHBoxLayout(bar); hlay.setContentsMargins(16,10,16,10)
        # logo
        logo = QtWidgets.QLabel(); logo.setFixedSize(36,36)
        pth = _find_logo()
        if pth:
            pm = QtGui.QPixmap(pth).scaled(36,36, QtCore.Qt.KeepAspectRatio, QtCore.Qt.SmoothTransformation)
            logo.setPixmap(pm)
        else:
            pm = QtGui.QPixmap(36,36); pm.fill(QtCore.Qt.transparent)
            qp = QtGui.QPainter(pm)
            grad = QtGui.QLinearGradient(0,0,36,36)
            grad.setColorAt(0, QtGui.QColor(124,77,255))
            grad.setColorAt(1, QtGui.QColor(3,218,198))
            qp.setBrush(grad); qp.setPen(QtCore.Qt.NoPen); qp.drawRoundedRect(0,0,36,36,8,8); qp.end()
            logo.setPixmap(pm)
        title = QtWidgets.QLabel("nPhoneKIT")
        title.setObjectName("AppTitle")
        subtitle = QtWidgets.QLabel(f"v{VERSION}")
        subtitle.setStyleSheet("color: rgba(255,255,255,0.85); font-size:13px;")

        tbox = QtWidgets.QVBoxLayout(); tbox.setSpacing(0)
        tbox.addWidget(title); tbox.addWidget(subtitle)

        btnSettings = QtWidgets.QPushButton(strings.get('settingsMenuTitleText','Settings'))
        btnSettings.clicked.connect(self.open_settings)

        addons = QtWidgets.QPushButton("Add-ons")
        addons.clicked.connect(self.open_addons)
        hlay.addWidget(logo)
        hlay.addSpacing(10)
        hlay.addLayout(tbox)
        hlay.addStretch(1)
        hlay.addWidget(addons)
        hlay.addWidget(btnSettings)
        return bar

    def _brand_tab(self, title, actions):
        w = QtWidgets.QWidget()
        main = QtWidgets.QVBoxLayout(w)
        main.setContentsMargins(6, 6, 6, 6)
        main.setSpacing(16)

        def add_section(section_title, items, primary_first=False):
            # Section header
            lbl = QtWidgets.QLabel(section_title)
            lbl.setStyleSheet("font-size:30px; font-weight:700; font-family: 'Fira Sans', 'Segoe UI', 'Ubuntu', 'Inter', 'Noto Color Emoji', sans-serif; color:#CFCFCF; margin-left:4px;")
            main.addWidget(lbl)

            grid = QtWidgets.QGridLayout()
            grid.setHorizontalSpacing(12)
            grid.setVerticalSpacing(12)

            for i, (label, tooltip, fn) in enumerate(items):
                btn = QtWidgets.QPushButton(label)
                btn.setToolTip(tooltip)
                btn.setMinimumHeight(48)

                # Primary styling for first item if requested
                if primary_first and i == 0:
                    btn.setStyleSheet(PRIMARY_BTN_QSS)
                else:
                    btn.setStyleSheet(SECONDARY_BTN_QSS)

                btn.clicked.connect(partial(self.dispatch, fn))

                card = QtWidgets.QFrame()
                card.setStyleSheet("""
                    QFrame {
                        background: rgba(255,255,255,0.02);
                        border: 1px solid #2A2A2A;
                        border-radius: 12px;
                    }
                """)
                v = QtWidgets.QVBoxLayout(card)
                v.setContentsMargins(10,10,10,10)
                v.addWidget(btn)

                grid.addWidget(card, i // 2, i % 2)

            main.addLayout(grid)


        add_section("Leave Feedback" if title == "Feedback" else "Device Tools", actions)
        main.addStretch(1)
        return w

    def _build_brand_tabs(self):
        info = (strings["getVerInfo"], "Read Android firmware properties", verinfo)
        restart = ("Reboot", "Reboot via ADB", "reboot")
        tabs = {
            "Samsung": [
                info, restart,
                (strings["samRebootDownloadMode"], strings["samRebootDownloadModeInfo"], "download"),
                (strings["samImeiCheck"], "Open IMEI.info for manual entry", "imei"),
                (strings["samRemoveBloat"], strings["samRemoveBloatInfo"], "remove"),
            ],
            "Android": [info, restart],
            "ADB": [
                (strings["fbp"], strings["fbpInfo"], "battery"),
                (strings["rbp"], strings["rbpInfo"], resetBatteryPercent),
            ],
            "Recovery": [
                ("Find Google account", "Google account recovery", "google"),
                ("Samsung reset guide", "Official Samsung instructions", "samsung"),
            ],
            "Feedback": [
                (strings["featureRequest"], "Open GitHub", "feature_request"),
                (strings["bugReport"], "Open GitHub", "bug_report"),
            ],
        }
        self.core_tabs = tuple(tabs)
        found, errors = npk_addons.discover(ADDON_DIRS, self.core_tabs)
        for error in errors:
            print("Add-on FAIL", error)
        for key, addon in found.items():
            if key not in self.disabled_addons():
                tabs[addon["tab"]] = npk_addons.actions(addon)

        selected = self.tabs.tabText(self.tabs.currentIndex())
        while self.tabs.count():
            page = self.tabs.widget(0)
            self.tabs.removeTab(0)
            page.deleteLater()
        self._brand_index.clear()
        for title, actions in tabs.items():
            self._brand_index[title] = self.tabs.addTab(self._brand_tab(title, actions), title)

        self.set_brand(selected)

    def disabled_addons(self):
        value = self._settings.get("disabled_addons")
        return [v for v in value if isinstance(v, str)] if isinstance(value, list) else []

    def open_addons(self):
        dialog = npk_addons.Manager(self, ADDON_DIRS, self.core_tabs, self.disabled_addons())
        if dialog.exec_() == QtWidgets.QDialog.Accepted:
            updated = dict(self._settings, disabled_addons=dialog.selection())
            try:
                save_settings(updated)
            except OSError as error:
                QtWidgets.QMessageBox.warning(self, "Add-ons", str(error))
            else:
                self._settings = updated
                self._build_brand_tabs()
        dialog.deleteLater()

    def choose_packages(self):
        dialog = QtWidgets.QDialog(self)
        dialog.setWindowTitle("Remove Bloatware")
        dialog.resize(510, 480)
        layout = QtWidgets.QVBoxLayout(dialog)
        layout.addWidget(QtWidgets.QLabel("Uninstall selected apps for user 0. App data may be lost."))
        items = QtWidgets.QListWidget()
        layout.addWidget(items)
        for package in sorted(set(SAMSUNG_PACKAGES)):
            item = QtWidgets.QListWidgetItem(package, items)
            item.setCheckState(QtCore.Qt.Unchecked)
        buttons = QtWidgets.QDialogButtonBox(QtWidgets.QDialogButtonBox.Cancel)
        buttons.addButton("Uninstall selected", QtWidgets.QDialogButtonBox.AcceptRole)
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        layout.addWidget(buttons)
        if dialog.exec_():
            return [items.item(i).text() for i in range(items.count())
                    if items.item(i).checkState() == QtCore.Qt.Checked]

    def dispatch(self, action):
        issues = "https://github.com/nlckysolutions/nPhoneKIT/issues/new?template="
        links = {
            "imei": "https://www.imei.info/",
            "feature_request": issues + "feature_request.md",
            "bug_report": issues + "bug_report.md",
            "google": "https://accounts.google.com/signin/usernamerecovery",
            "samsung": "https://www.samsung.com/ru/support/mobile-devices/perform-a-factory-reset-on-samsung-galaxy-device/",
        }
        if action in links:
            url = links[action]
            if not QtGui.QDesktopServices.openUrl(QtCore.QUrl(url)):
                print(" FAIL Cannot open", url)
            return
        if action == "battery":
            value, ok = QtWidgets.QInputDialog.getInt(self, "nPhoneKIT", "Battery %", 50, 0, 100)
            if not ok:
                return
            action = partial(setFakeBatteryPercent, level=value)
        elif action == "remove":
            packages = self.choose_packages()
            if not packages:
                return
            action = partial(bloatRemove, packages=packages)
        elif action in ("reboot", "download"):
            mode = ["download"] if action == "download" else []
            text = "Reboot connected phone" + (" to Download Mode?" if mode else "?")
            if QtWidgets.QMessageBox.question(self, "nPhoneKIT", text,
                    QtWidgets.QMessageBox.Yes | QtWidgets.QMessageBox.No,
                    QtWidgets.QMessageBox.No) != QtWidgets.QMessageBox.Yes:
                return
            action = lambda device: print(device("reboot", *mode) or " OK")
        self.run_task(lambda: action(connected_device()))

    def set_brand(self, name):
        idx = self._brand_index.get(name)
        if idx is not None:
            self.tabs.setCurrentIndex(idx)

    # ----- run task with spinner & thread -----
    def run_task(self, fn):
        self.overlay.start()
        worker = Worker(fn)
        worker.signals.finished.connect(self.overlay.stop)
        worker.signals.error.connect(lambda e: print(f" FAIL {e}"))
        self.pool.start(worker)

    # ----- settings -----
    def open_settings(self):
        dlg = SettingsDialog(self, settings=self._settings)
        if dlg.exec_() == QtWidgets.QDialog.Accepted:
            self._settings = dlg.settings
            # immediately apply theme if toggled
            self.apply_theme(self._settings.get("dark_theme", True), self._settings.get("hacker_font", False))

    def apply_theme(self, dark, hacker):
        self.setStyleSheet(_material_qss(dark=dark, hacker=hacker))

    # ----- nice fade-in -----
    def _fade_in(self):
        self.setWindowOpacity(0.0)
        anim = QtCore.QPropertyAnimation(self, b"windowOpacity", self)
        anim.setDuration(400 if not self._settings.get("slower_animations", False) else 900)
        anim.setStartValue(0.0); anim.setEndValue(1.0); anim.start(QtCore.QAbstractAnimation.DeleteWhenStopped)

current_brand = strings.get('brandCurrent', 'Samsung')

def select_brand(name):
    global current_brand
    current_brand = name
    if MainWindow.instance:
        MainWindow.instance.set_brand(name)

def set_brand(name):
    select_brand(name)

# --- Instant / Tunable Tooltips for PyQt5 ---
class InstantTooltips(QtCore.QObject):
    """
    Global tooltip accelerator.
    - delay_ms: how long to wait before showing (0 = instant)
    - hide_ms: auto-hide after N ms (<=0 disables auto-hide)
    """
    def __init__(self, delay_ms=100, hide_ms=0, parent=None):
        super().__init__(parent)
        self.delay_ms = max(0, int(delay_ms))
        self.hide_ms = int(hide_ms)
        self._timer = QtCore.QTimer(self)
        self._timer.setSingleShot(True)
        self._pending = None  # (global_pos, widget, text)

    def eventFilter(self, obj, event):
        et = event.type()
        if et == QtCore.QEvent.ToolTip:
            text = obj.toolTip() if hasattr(obj, "toolTip") else ""
            if not text:
                QtWidgets.QToolTip.hideText()
                return True
            pos = obj.mapToGlobal(event.pos())
            if self.delay_ms == 0:
                QtWidgets.QToolTip.showText(pos, text, obj)
                if self.hide_ms > 0:
                    QtCore.QTimer.singleShot(self.hide_ms, QtWidgets.QToolTip.hideText)
            else:
                self._pending = (pos, obj, text)
                self._timer.stop()
                self._timer.timeout.disconnect() if self._timer.receivers(self._timer.timeout) else None
                self._timer.timeout.connect(self._show_pending)
                self._timer.start(self.delay_ms)
            return True  # we handled it (prevents default slow tooltip)
        elif et in (QtCore.QEvent.Leave, QtCore.QEvent.FocusOut):
            QtWidgets.QToolTip.hideText()
        return False

    def _show_pending(self):
        if not self._pending:
            return
        pos, w, text = self._pending
        self._pending = None
        if w and w.isVisible():
            QtWidgets.QToolTip.showText(pos, text, w)
            if self.hide_ms > 0:
                QtCore.QTimer.singleShot(self.hide_ms, QtWidgets.QToolTip.hideText)

# ------------- entry point -------------
def main():
    app = QtWidgets.QApplication(sys.argv)
    # apply tooltip palette for visibility
    pal = app.palette()
    pal.setColor(QtGui.QPalette.ToolTipBase, QtGui.QColor(42,42,42))
    pal.setColor(QtGui.QPalette.ToolTipText, QtGui.QColor(240,240,240))
    app.setPalette(pal)
    app.setFont(QFont("Sans Serif"))

    fast_tips = InstantTooltips(delay_ms=1, hide_ms=299000)
    app.installEventFilter(fast_tips)

    win = MainWindow()
    win.show()

    if "--smoke-test" in sys.argv:
        QtCore.QTimer.singleShot(150, app.quit)
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
