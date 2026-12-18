import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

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


if __name__ == "__main__":
    unittest.main()
