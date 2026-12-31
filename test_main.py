import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import main


class CliTests(unittest.TestCase):
    def test_leaf_names(self):
        self.assertEqual(main.parse_deps('app: lib\nlib: '), {'app': ['lib'], 'lib': []})

    @patch('webbrowser.open')
    @patch('main.check_brew_installed', return_value=True)
    @patch('main.get_brew_deps', return_value='app: lib\nlib: ')
    def test_export(self, deps, brew, browser):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'test map.html'
            with patch('sys.argv', ['brew-map', '--no-open', '-o', str(path)]):
                self.assertEqual(main.main(), 0)
                self.assertIn('vis.Network', path.read_text())
                browser.assert_not_called()
                path.unlink()
                path.mkdir()
                self.assertEqual(main.main(), 1)
