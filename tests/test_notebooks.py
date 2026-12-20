"""Check the notebook experience without requiring Jupyter or source downloads."""

import base64
import json
import unittest

from sources import ROOT


class Notebooks(unittest.TestCase):
    def test_executed_python_notebooks(self):
        notebooks = sorted(ROOT.glob("*.ipynb"))
        self.assertEqual(len(notebooks), 3)
        for path in notebooks:
            with self.subTest(notebook=path.name):
                book = json.loads(path.read_text(encoding="utf-8"))
                self.assertEqual(book["metadata"]["kernelspec"]["language"], "python")
                cells = [c for c in book["cells"] if c["cell_type"] == "code"]
                self.assertGreater(len(cells), 0)
                self.assertEqual(
                    [c["execution_count"] for c in cells], list(range(1, len(cells) + 1))
                )
                charts = 0
                for cell in cells:
                    compile("".join(cell["source"]), path.name, "exec")
                    for output in cell["outputs"]:
                        self.assertNotEqual(output["output_type"], "error")
                        if "image/png" in output.get("data", {}):
                            image = base64.b64decode(output["data"]["image/png"])
                            self.assertTrue(image.startswith(b"\x89PNG\r\n\x1a\n"))
                            charts += 1
                self.assertGreaterEqual(charts, 2)
