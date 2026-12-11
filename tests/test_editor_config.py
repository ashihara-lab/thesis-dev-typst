"""Static contract checks for the optional build button (not a GUI test)."""
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]

def config(name):
    return json.loads((ROOT / ".vscode" / name).read_text(encoding="utf-8"))

class EditorConfigTests(unittest.TestCase):
    def test_button_uses_existing_default_build_task(self):
        settings = config("settings.json")
        buttons = settings["actionButtons"]["commands"]
        self.assertEqual(len(buttons), 2)
        button = buttons[0]
        self.assertTrue(button["useVsCodeApi"])
        self.assertTrue(button["saveAll"])
        self.assertEqual(button["command"], "workbench.action.tasks.build")
        self.assertEqual(settings["task.saveBeforeRun"], "always")
        self.assertIn("seunlanlege.action-buttons", config("extensions.json")["recommendations"])
        defaults = [task for task in config("tasks.json")["tasks"]
                    if isinstance(task.get("group"), dict)
                    and task["group"].get("kind") == "build"
                    and task["group"].get("isDefault")]
        self.assertEqual(len(defaults), 1)
        task = defaults[0]
        self.assertEqual(task["label"], "Typst: Build thesis")
        self.assertEqual(task["command"], "python3")
        self.assertEqual(task["args"], ["tools/project.py", "build", "thesis", "--strict", "--open"])
        self.assertEqual(task["windows"]["command"], "py")
        self.assertEqual(task["windows"]["args"], ["-3", *task["args"]])
        chapter_button = buttons[1]
        self.assertEqual(chapter_button["command"], "workbench.action.tasks.runTask")
        self.assertEqual(chapter_button["args"], ["Typst: Build chapter"])
        self.assertTrue(chapter_button["saveAll"])
        chapter = next(t for t in config("tasks.json")["tasks"] if t["label"] == "Typst: Build chapter")
        self.assertEqual(chapter["args"], ["tools/project.py", "chapter", "--file", "${file}", "--open"])
        self.assertEqual(chapter["windows"]["args"], ["-3", *chapter["args"]])

if __name__ == "__main__":
    unittest.main()
