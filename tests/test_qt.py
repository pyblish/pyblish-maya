"""Select the initialized host's Qt binding without importing a second one."""

import importlib
import sys
import types
import unittest
from unittest.mock import patch


class QtTests(unittest.TestCase):
    def load(self, version, qt5_available=True, qt6_available=True):
        maya = types.ModuleType("maya")
        maya.cmds = types.SimpleNamespace(about=lambda **kwargs: version)
        maya.mel = types.SimpleNamespace()
        qt5 = types.ModuleType("pyblish_maya.vendor.Qt")
        qt6 = types.ModuleType("PySide6")
        for module in (qt5, qt6):
            module.QtWidgets = types.SimpleNamespace(QWidget=type("Widget", (), {}))
            module.QtGui = object()
        with patch.dict(
            sys.modules,
            {
                "maya": maya,
                "PySide6": qt6 if qt6_available else None,
                "pyblish_maya.vendor.Qt": qt5 if qt5_available else None,
            },
        ):
            for name in list(sys.modules):
                if name == "pyblish_maya" or name.startswith("pyblish_maya."):
                    if name != "pyblish_maya.vendor.Qt":
                        sys.modules.pop(name)
            lib = importlib.import_module("pyblish_maya.lib")
            expected = qt6 if version.startswith("6.") else qt5
            self.assertIs(lib.QtWidgets, expected.QtWidgets)
            self.assertIs(lib.QtGui, expected.QtGui)
            return lib

    def test_qt6_host_does_not_import_legacy_binding(self):
        self.load("6.5.3", qt5_available=False)

    def test_qt5_host_keeps_vendor_binding_when_pyside6_is_installed(self):
        self.load("5.15.2", qt6_available=True)

    def test_qt5_host_does_not_require_pyside6(self):
        self.load("5.15.2", qt6_available=False)

    def test_qt6_host_does_not_fall_back_to_another_binding(self):
        with self.assertRaises(ImportError):
            self.load("6.5.3", qt6_available=False)


if __name__ == "__main__":
    unittest.main()
