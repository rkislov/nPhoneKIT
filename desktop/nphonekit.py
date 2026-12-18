#!/usr/bin/python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""nPhoneKIT Desktop — authorized Android diagnostics."""
import os
import shutil
import sys
from pathlib import Path

from PyQt5 import QtWidgets as W
from PyQt5.QtCore import QProcess, QTimer

ACTIONS = {
    "Система": ["shell", "getprop"],
    "Батарея": ["shell", "dumpsys", "battery"],
    "Хранилище": ["shell", "df", "-h", "/data"],
    "Приложения": ["shell", "pm", "list", "packages", "-3"],
}
FIELDS = {
    "ro.product.manufacturer": "Производитель",
    "ro.product.model": "Модель",
    "ro.build.version.release": "Android",
    "ro.build.version.security_patch": "Патч безопасности",
    "ro.build.display.id": "Сборка",
    "ro.product.cpu.abi": "Архитектура",
}


def find_adb():
    paths = [os.environ.get("PATH", ""), "/opt/homebrew/bin", "/usr/local/bin",
             str(Path.home() / "Library/Android/sdk/platform-tools"),
             str(Path.home() / "Android/Sdk/platform-tools")]
    return shutil.which("adb", path=os.pathsep.join(filter(None, paths)))


def devices(output):
    for line in output.splitlines():
        serial, sep, state = line.partition("\t")
        if sep and serial and state.strip():
            yield serial, state.strip()


def system_report(output):
    props = {}
    for line in output.splitlines():
        key, sep, value = line.partition("]: [")
        if sep:
            props[key.lstrip("[")] = value.rstrip("]")
    return "\n".join(f"{label}    {props.get(key, '—')}" for key, label in FIELDS.items())


class Window(W.QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("nPhoneKIT Desktop")
        self.resize(760, 490)
        layout = W.QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(14)
        layout.addWidget(W.QLabel("<h2>nPhoneKIT &nbsp;·&nbsp; Диагностика Android</h2>"))
        row = W.QHBoxLayout()
        layout.addLayout(row)
        self.combo = W.QComboBox()
        row.addWidget(self.combo, 1)
        self.refresh = W.QPushButton("Обновить")
        row.addWidget(self.refresh)
        self.actions = W.QWidget()
        buttons = W.QHBoxLayout(self.actions)
        buttons.setContentsMargins(0, 0, 0, 0)
        for label in ACTIONS:
            button = W.QPushButton(label)
            button.clicked.connect(lambda _, name=label: self.start(name))
            buttons.addWidget(button)
        layout.addWidget(self.actions)
        self.command = W.QLabel()
        layout.addWidget(self.command)
        self.output = W.QPlainTextEdit()
        self.output.setReadOnly(True)
        layout.addWidget(self.output)
        self.process = QProcess(self)
        self.timer = QTimer(self, singleShot=True)
        self.timer.timeout.connect(self.process.kill)
        self.process.finished.connect(self.finished)
        self.process.errorOccurred.connect(self.error)
        self.refresh.clicked.connect(lambda: self.start())
        self.combo.currentIndexChanged.connect(self.selected)
        self.actions.setEnabled(False)

    def selected(self):
        item = self.combo.currentData()
        self.actions.setEnabled(bool(item and item[1] == "device"))
        self.command.clear()
        if not item:
            msg = "Подключите телефон по USB, включите отладку и нажмите «Обновить»."
        elif item[1] == "device":
            msg = "Устройство готово. Выберите раздел диагностики."
        elif item[1] == "unauthorized":
            msg = "Подтвердите отладку на телефоне и нажмите «Обновить»."
        else:
            msg = "Проверьте подключение и права доступа к USB. Затем обновите список."
        self.output.setPlainText(msg)

    def start(self, action=None):
        adb = find_adb()
        if not adb:
            self.combo.clear()
            self.command.clear()
            self.output.setPlainText("ADB не найден. Установите Android Platform Tools и нажмите «Обновить».")
            return
        self.action = action
        if action:
            serial, state = self.combo.currentData()
            if state != "device":
                return
            args = ["-s", serial, *ACTIONS[action]]
        else:
            self.previous = self.combo.currentData()
            self.combo.clear()
            args = ["devices"]
        self.command.setText("adb " + " ".join(args))
        self.output.setPlainText("Получение данных…")
        self.busy(True)
        self.timer.start(15000)
        self.process.start(adb, args)

    def busy(self, value):
        self.refresh.setEnabled(not value)
        self.combo.setEnabled(not value)
        item = self.combo.currentData()
        self.actions.setEnabled(bool(not value and item and item[1] == "device"))

    def error(self, code):
        if code == QProcess.FailedToStart:
            self.timer.stop()
            self.busy(False)
            self.output.setPlainText(self.process.errorString())

    def finished(self, code, status):
        timeout = not self.timer.isActive()
        self.timer.stop()
        self.busy(False)
        data = bytes(self.process.readAllStandardOutput()).decode(errors="replace")
        err = bytes(self.process.readAllStandardError()).decode(errors="replace")
        if timeout or code or status != QProcess.NormalExit:
            self.output.setPlainText("Время ожидания истекло." if timeout else err or "Ошибка ADB")
        elif self.action:
            self.output.setPlainText(system_report(data) if self.action == "Система" else data or "Нет данных")
        else:
            for serial, state in devices(data):
                self.combo.addItem(f"{serial}   ·   {state}", (serial, state))
                if self.previous and self.previous[0] == serial:
                    self.combo.setCurrentIndex(self.combo.count() - 1)
            self.selected()


if __name__ == "__main__":
    app = W.QApplication(sys.argv)
    app.setStyle("Fusion")
    app.setStyleSheet("""
        QWidget {background:#121212;color:#EAEAEA;font-size:14px}
        QPushButton,QComboBox,QPlainTextEdit {background:#1E1E1E;border:1px solid #444;
            border-radius:8px;padding:10px}
        QPushButton:hover {background:#5E35B1}
        QPushButton:disabled {color:#888}
        QPlainTextEdit {font-family:Menlo,monospace}
    """)
    window = Window()
    window.show()
    if "--smoke-test" in sys.argv:
        QTimer.singleShot(100, app.quit)
    else:
        window.start()
    sys.exit(app.exec_())
