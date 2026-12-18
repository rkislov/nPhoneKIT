import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from nphonekit import W, Window, devices


class DesktopTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = W.QApplication([])

    def test_empty(self):
        self.assertEqual(list(devices("List of devices attached\n\n")), [])

    def test_scan_and_query(self):
        with tempfile.TemporaryDirectory() as directory:
            adb = Path(directory) / "adb"
            adb.write_text("""#!/bin/sh
case "$*" in
  devices) printf 'List of devices attached\\nA\\tunauthorized\\nB\\tdevice\\n' ;;
  '-s B shell getprop') echo '[ro.product.model]: [Test Phone]' ;;
  *) exit 1 ;;
esac
""")
            adb.chmod(0o755)
            with patch.dict(os.environ, PATH=directory):
                window = Window()
                window.start()
                self.assertTrue(window.process.waitForFinished(3000))
                self.assertEqual(window.combo.count(), 2)
                self.assertFalse(window.actions.isEnabled())
                window.combo.setCurrentIndex(1)
                self.assertTrue(window.actions.isEnabled())
                window.start("Система")
                self.assertTrue(window.process.waitForFinished(3000))
                self.assertIn("Test Phone", window.output.toPlainText())
                window.start()
                self.assertTrue(window.process.waitForFinished(3000))
                self.assertEqual(window.combo.currentData()[0], "B")


if __name__ == "__main__":
    unittest.main()
