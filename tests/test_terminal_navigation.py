"""Static integrity checks for the Streamlit terminal navigation.

These tests do not replace a browser smoke test, but they catch missing page
targets and syntax errors before a change reaches the deployed app.
"""
import ast
import re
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

    def test_overview_page_links_target_existing_pages(self):
        home = PAGES_DIR / "home.py"
        source = home.read_text(encoding="utf-8")
        targets = re.findall(r"""st\.page_link\(\s*["']([^"']+)["']""", source)
        self.assertTrue(targets, "No static st.page_link targets found on the overview page")
        for target in targets:
            with self.subTest(target=target):
                self.assertTrue((ROOT / target).is_file(), f"Missing overview page link target: {target}")

    def test_application_and_page_sources_parse(self):
        source_files = [APP_FILE, *sorted(PAGES_DIR.glob("*.py"))]
        for path in source_files:
            with self.subTest(path=str(path.relative_to(ROOT))):
                ast.parse(path.read_text(encoding="utf-8"), filename=str(path))


if __name__ == "__main__":
    unittest.main()
