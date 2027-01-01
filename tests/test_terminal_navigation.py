"""Static integrity checks for the Streamlit terminal navigation.

These tests do not replace a browser smoke test, but they catch missing page
targets and syntax errors before a change reaches the deployed app.
"""
import ast
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
APP_FILE = ROOT / "app.py"
PAGES_DIR = ROOT / "pages"


class TerminalNavigationTests(unittest.TestCase):
    def test_app_page_targets_exist(self):
        source = APP_FILE.read_text(encoding="utf-8")
        tree = ast.parse(source, filename=str(APP_FILE))
        page_targets = []
        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
                if node.func.attr == "Page" and node.args:
                    first = node.args[0]
                    if isinstance(first, ast.Constant) and isinstance(first.value, str):
                        page_targets.append(first.value)
        self.assertTrue(page_targets, "No st.Page declarations found in app.py")
        for target in page_targets:
            with self.subTest(target=target):
                self.assertTrue((ROOT / target).is_file(), f"Missing navigation target: {target}")

    def test_overview_module_targets_exist(self):
        home = PAGES_DIR / "home.py"
        tree = ast.parse(home.read_text(encoding="utf-8"), filename=str(home))
        targets = sorted({
            node.value for node in ast.walk(tree)
            if isinstance(node, ast.Constant)
            and isinstance(node.value, str)
            and node.value.startswith("pages/")
            and node.value.endswith(".py")
        })
        self.assertTrue(targets, "No page targets found in the overview module declarations")
        for target in targets:
            with self.subTest(target=target):
                self.assertTrue((ROOT / target).is_file(), f"Missing overview module target: {target}")

    def test_navigation_page_icons_use_emoji(self):
        tree = ast.parse(APP_FILE.read_text(encoding="utf-8"), filename=str(APP_FILE))
        page_calls = [
            node for node in ast.walk(tree)
            if isinstance(node, ast.Call)
            and isinstance(node.func, ast.Attribute)
            and isinstance(node.func.value, ast.Name)
            and node.func.value.id == "st"
            and node.func.attr == "Page"
        ]
        self.assertEqual(len(page_calls), 6)
        supported_icons = {"📊", "📈", "🏦", "🔗", "⛏️", "🌐"}
        actual_icons = {
            keyword.value.value
            for call in page_calls
            for keyword in call.keywords
            if keyword.arg == "icon" and isinstance(keyword.value, ast.Constant)
        }
        self.assertEqual(actual_icons, supported_icons)

    def test_overview_separates_endpoint_health_from_observation_age(self):
        home = PAGES_DIR / "home.py"
        source = home.read_text(encoding="utf-8")
        tree = ast.parse(source, filename=str(home))
        string_constants = {
            node.value for node in ast.walk(tree)
            if isinstance(node, ast.Constant) and isinstance(node.value, str)
        }
        self.assertIn("Endpoint / schema", string_constants)
        self.assertIn("Latest observation age", string_constants)
        self.assertIn("format_observation_age", {
            node.func.id for node in ast.walk(tree)
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
        })
        self.assertIn("no universal cutoff is assumed", source)

    def test_application_and_page_sources_parse(self):
        source_files = [APP_FILE, *sorted(PAGES_DIR.glob("*.py"))]
        for path in source_files:
            with self.subTest(path=str(path.relative_to(ROOT))):
                ast.parse(path.read_text(encoding="utf-8"), filename=str(path))


if __name__ == "__main__":
    unittest.main()
