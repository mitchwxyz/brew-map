import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import main
from brew_map import analyze


class CliTests(unittest.TestCase):
    def test_leaf_names(self):
        self.assertEqual(
            main.parse_deps("app: lib\nlib: "), {"app": ["lib"], "lib": []}
        )

    @patch("webbrowser.open")
    @patch("main.installed_sizes", return_value={"lib": 123})
    @patch("main.brew")
    def test_export(self, brew, sizes, browser):
        brew.side_effect = ["app: lib\nlib: ", "app", "", "/Cellar"] * 3
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "test map.html"
            args = ["brew-map", "-o", str(path)]
            with patch("sys.argv", [*args, "--no-open"]):
                self.assertEqual(main.main(), 0)
                html = path.read_text()
                self.assertIn("vis.Network", html)
                self.assertIn('"kib": 123', html)
                self.assertIn('"reason": ["app", "lib"]', html)
                self.assertNotIn("<script src=", html)
                browser.assert_not_called()
            with patch("sys.argv", args):
                self.assertEqual(main.main(), 0)
                browser.assert_called_once_with(path.resolve().as_uri())
                path.unlink()
                path.mkdir()
                self.assertEqual(main.main(), 1)
                browser.assert_called_once()


class ExplorerTests(unittest.TestCase):
    def test_shared_dependency_and_removal_impact(self):
        graph = analyze(
            {"app": ["mid"], "other": ["lib"], "mid": ["lib"], "lib": []},
            {"app", "other"},
            set(),
            {"lib": 42},
        )
        self.assertEqual(graph.nodes["app"]["direct"], ["mid"])
        self.assertEqual(graph.nodes["app"]["dependencies"], ["lib", "mid"])
        lib = graph.nodes["lib"]
        self.assertEqual(lib["affected"], ["app", "mid", "other"])
        self.assertEqual(lib["reason"], ["other", "lib"])
        self.assertEqual(lib["kib"], 42)

    def test_only_confirmed_dependency_leaves_are_candidates(self):
        graph = analyze(
            {"unused": [], "cask_dep": [], "tool": ["lib"], "lib": []},
            set(),
            {"unused", "lib"},
            {},
        )
        self.assertEqual(graph.nodes["unused"]["kind"], "Review")
        self.assertEqual(graph.nodes["cask_dep"]["kind"], "Dependency")
        self.assertEqual(graph.nodes["lib"]["kind"], "Dependency")
        self.assertEqual(graph.nodes["lib"]["reason"], [])
