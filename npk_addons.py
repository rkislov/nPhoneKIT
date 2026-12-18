"""Declarative nPhoneKIT add-ons. Manifest values select predefined operations."""
import json
import re

import npk_reports
from functools import partial

from PyQt5 import QtCore, QtGui, QtWidgets as W


OPERATIONS = {
    "wifi": ("cmd", "wifi", "status"),
    "battery": ("dumpsys", "battery"),
    "storage": ("df", "-h", "/data"),
    "model": ("getprop", "ro.product.model"),
    "android": ("getprop", "ro.build.version.release"),
    "resolution": ("wm", "size"),
    "density": ("wm", "density"),
    "uptime": ("uptime",),
}


def valid_text(value):
    return (isinstance(value, str) and 0 < len(value) <= 32 and value.isprintable()
            and value == value.strip() and "&" not in value)


def read_manifest(path):
    if path.is_symlink() or not path.is_file() or path.stat().st_size > 32768:
        raise ValueError("Expected a regular .json or .py file up to 32 KiB")
    source = path.read_text(encoding="utf-8-sig")
    reports = ()
    if path.suffix == ".py":
        data, reports = npk_reports.parse(source)
    else:
        data = json.loads(source)
    if (not isinstance(data, dict) or set(data) != {"api", "id", "tab", "buttons"}
            or type(data["api"]) is not int or data["api"] != 1):
        raise ValueError("Expected api 1, id, tab and buttons")
    if not isinstance(data["id"], str) or not re.fullmatch(r"[a-z][a-z0-9._-]{0,63}", data["id"]):
        raise ValueError("Invalid id")
    if not valid_text(data["tab"]):
        raise ValueError("Invalid tab name")
    buttons = data["buttons"]
    if not isinstance(buttons, list) or not 1 <= len(buttons) <= 8:
        raise ValueError("Expected 1–8 buttons")
    labels = set()
    for button in buttons:
        if not isinstance(button, dict) or set(button) != {"label", "steps"}:
            raise ValueError("Expected label and steps")
        label, steps = button["label"], button["steps"]
        if not valid_text(label) or label.casefold() in labels:
            raise ValueError("Invalid or duplicate label")
        labels.add(label.casefold())
        if (not isinstance(steps, list) or not 1 <= len(steps) <= 8
                or any(not isinstance(s, str) or s not in OPERATIONS for s in steps)):
            raise ValueError("Expected 1–8 known operations")
    for button, body in zip(buttons, reports):
        button["report"] = body
    return data


def discover(folders, reserved):
    found, errors = {}, []
    tabs = {name.casefold() for name in reserved}
    for folder in folders:
        try:
            files = sorted([*folder.glob("*.json"), *folder.glob("*.py")])
        except OSError as error:
            errors.append(str(error))
            continue
        for path in files:
            try:
                data = read_manifest(path)
                if data["id"] in found or data["tab"].casefold() in tabs:
                    raise ValueError("Duplicate id or tab name")
                tabs.add(data["tab"].casefold())
                found[data["id"]] = data
            except (OSError, ValueError, SyntaxError, RecursionError, OverflowError) as error:
                errors.append(f"{path.name}: {error}")
    return found, errors


def run_steps(device, steps, report=None):
    if report:
        inputs = {step: device("shell", *OPERATIONS[step]) for step in steps}
        print(npk_reports.render(report, inputs))
        return
    for step in steps:
        print(f"— {step} —")
        print(device("shell", *OPERATIONS[step]))


def actions(data):
    return [(b["label"], " → ".join(b["steps"]), partial(run_steps, steps=tuple(b["steps"]), report=b.get("report")))
            for b in data["buttons"]]


class Manager(W.QDialog):
    def __init__(self, parent, folders, reserved, disabled):
        super().__init__(parent)
        self.folders = folders
        self.reserved = reserved
        self.disabled = set(disabled)
        self.setWindowTitle("nPhoneKIT • Add-ons")
        self.resize(540, 340)
        layout = W.QVBoxLayout(self)
        layout.addWidget(W.QLabel("Enable add-ons and click Apply to refresh the tabs."))
        self.items = W.QListWidget()
        layout.addWidget(self.items)
        self.errors = W.QPlainTextEdit()
        self.errors.setReadOnly(True)
        self.errors.setMaximumHeight(90)
        layout.addWidget(self.errors)
        row = W.QDialogButtonBox()
        row.addButton("Open folder", row.ActionRole).clicked.connect(self.open_folder)
        row.addButton("Reload", row.ActionRole).clicked.connect(self.reload)
        row.addButton(row.Cancel).clicked.connect(self.reject)
        row.addButton(row.Apply).clicked.connect(self.accept)
        layout.addWidget(row)
        self.reload()

    def open_folder(self):
        folder = self.folders[-1]
        try:
            folder.mkdir(parents=True, exist_ok=True)
            if not QtGui.QDesktopServices.openUrl(QtCore.QUrl.fromLocalFile(str(folder))):
                raise OSError(f"Cannot open {folder}")
        except OSError as error:
            W.QMessageBox.warning(self, "Add-ons", str(error))

    def selection(self):
        for i in range(self.items.count()):
            item = self.items.item(i)
            key = item.data(QtCore.Qt.UserRole)
            if item.checkState() == QtCore.Qt.Checked:
                self.disabled.discard(key)
            else:
                self.disabled.add(key)
        return sorted(self.disabled)

    def reload(self):
        self.selection()
        self.items.clear()
        found, errors = discover(self.folders, self.reserved)
        for key, data in found.items():
            item = W.QListWidgetItem(f"{data['tab']}   ·   {key}", self.items)
            item.setData(QtCore.Qt.UserRole, key)
            item.setCheckState(QtCore.Qt.Unchecked if key in self.disabled else QtCore.Qt.Checked)
            item.setToolTip("\n".join(b["label"] for b in data["buttons"]))
        self.errors.setPlainText("\n".join(errors))
        self.errors.setVisible(bool(errors))
