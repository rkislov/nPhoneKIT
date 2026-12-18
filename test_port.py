import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, call, patch

import npk_addons

import main


class PortTests(unittest.TestCase):
    def test_device(self):
        with patch.object(main, "adb", side_effect=["test", "device", "OK"]) as adb:
            main.resetBatteryPercent(main.connected_device())
            adb.assert_called_with("-s", "test", "shell", "dumpsys", "battery", "reset")

    def test_no_authorization(self):
        with patch.object(main, "adb", side_effect=["test", "unauthorized"]):
            with self.assertRaises(RuntimeError):
                main.connected_device()

    def test_battery(self):
        device = Mock(return_value="OK")
        with self.assertRaises(ValueError):
            main.setFakeBatteryPercent(device, 101)
        device.assert_not_called()
        main.setFakeBatteryPercent(device, 42)
        device.assert_called_once_with("shell", "dumpsys", "battery", "set", "level", "42")

    def test_package_selection(self):
        device = Mock(return_value="Samsung")
        with self.assertRaises(ValueError):
            main.bloatRemove(device, ["unknown"])
        self.assertEqual(device.call_count, 1)

    def test_settings(self):
        with tempfile.TemporaryDirectory() as folder:
            with patch.object(main, "SETTINGS_PATH", Path(folder) / "config/settings.json"):
                main.save_settings({"dark_theme": False})
                self.assertEqual(main.load_settings(), {"dark_theme": False})


class AddonTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)
        self.example = npk_addons.read_manifest(main.RESOURCES / "examples/display.json")

    def write(self, name, data):
        (self.folder / name).write_text(json.dumps(data), encoding="utf-8")

    def test_composite_action(self):
        device = Mock(return_value="OK")
        _, _, action = npk_addons.actions(self.example)[0]
        action(device)
        self.assertEqual(device.call_args_list, [
            call("shell", "getprop", "ro.product.model"),
            call("shell", "wm", "size"), call("shell", "wm", "density")])

    def test_invalid_addons_are_isolated(self):
        self.write("a.json", self.example)
        self.write("b.json", self.example)
        self.write("c.json", dict(self.example, id="reserved", tab="ADB"))
        self.write("d.json", dict(self.example, api=2))
        self.write("e.json", dict(self.example, buttons=[{"label": "X", "steps": ["unknown"]}]))
        (self.folder / "f.json").write_text("{")
        found, errors = npk_addons.discover([self.folder], ["ADB"])
        self.assertEqual(list(found), ["example.display"])
        self.assertEqual(len(errors), 5)

    def test_python_reports(self):
        manifest = npk_addons.read_manifest(main.RESOURCES / "examples/battery_report.py")
        charge, temperature = npk_addons.actions(manifest)
        device = Mock(side_effect=["S10e", "level: 9\nscale: 50", "temperature: 313", ""])
        with patch("builtins.print") as output:
            charge[2](device)
            output.assert_called_with("S10e · Низкий заряд 18%")
            temperature[2](device)
            output.assert_called_with("Температура батареи 31.3 °C")
            temperature[2](device)
            output.assert_called_with("Датчик температуры недоступен")

    def test_report_errors(self):
        source = (main.RESOURCES / "examples/battery_report.py").read_text(encoding="utf-8")
        for i, change in enumerate(["import sys", "run()", "def bad(", "while True: pass"]):
            (self.folder / f"bad{i}.py").write_text(source + "\n" + change, encoding="utf-8")
        (self.folder / "unknown.py").write_text(source.replace("model", "unknown"), encoding="utf-8")
        self.write("display.json", self.example)
        found, errors = npk_addons.discover([self.folder], [])
        self.assertEqual(list(found), ["example.display"])
        self.assertEqual(len(errors), 5)

    def test_changed_python_file(self):
        path = self.folder / "sample.py"
        source = (main.RESOURCES / "examples/battery_report.py").read_text(encoding="utf-8")
        for name in ("Charge A", "Charge B"):
            path.write_text(source.replace("Заряд в процентах", name), encoding="utf-8")
            found, errors = npk_addons.discover([self.folder], [])
            self.assertFalse(errors)
            self.assertEqual(npk_addons.actions(found["example.battery"])[0][0], name)

    def test_live_reload(self):
        app = main.QtWidgets.QApplication.instance() or main.QtWidgets.QApplication([])
        with patch.object(main, "ADDON_DIRS", (main.RESOURCES / "addons", self.folder)), \
                patch.object(main, "SETTINGS_PATH", self.folder / "config/settings.json"), \
                patch.object(sys, "stdout"), patch.object(sys, "stderr"):
            win = main.MainWindow()
            self.assertIn("Device", win._brand_index)
            self.assertNotIn("Display", win._brand_index)
            win.set_brand("Android")
            manager = npk_addons.Manager(win, main.ADDON_DIRS, win.core_tabs, [])
            self.write("display.json", self.example)
            example = main.RESOURCES / "examples/battery_report.py"
            (self.folder / "battery.py").write_bytes(example.read_bytes())
            manager.reload()
            self.assertEqual(manager.items.count(), 3)
            manager.items.item(0).setCheckState(main.QtCore.Qt.Unchecked)
            with patch.object(npk_addons, "Manager", return_value=manager), \
                    patch.object(manager, "exec_", return_value=manager.Accepted):
                win.open_addons()
            self.assertIn("Display", win._brand_index)
            self.assertIn("Батарея", win._brand_index)
            self.assertNotIn("Device", win._brand_index)
            self.assertEqual(win.tabs.tabText(win.tabs.currentIndex()), "Android")
            self.assertEqual(main.load_settings()["disabled_addons"], ["nphonekit.device"])
            win.close()
            app.processEvents()


if __name__ == "__main__":
    unittest.main()
