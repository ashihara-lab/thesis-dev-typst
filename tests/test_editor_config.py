"""Static contract checks for isolated editor configuration."""
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


def config(name):
    return json.loads((ROOT / ".vscode" / name).read_text(encoding="utf-8"))


class EditorConfigTests(unittest.TestCase):
    def test_default_and_chapter_build_tasks(self):
        settings = config("settings.json")
        self.assertNotIn("actionButtons", settings)
        self.assertEqual(settings["task.saveBeforeRun"], "always")
        self.assertEqual(config("extensions.json")["recommendations"], ["myriad-dreamin.tinymist"])
        self.assertFalse(settings["extensions.autoUpdate"])
        self.assertFalse(settings["extensions.autoCheckUpdates"])
        self.assertFalse(settings["git.enabled"])
        tasks = config("tasks.json")["tasks"]
        defaults = [task for task in tasks
                    if isinstance(task.get("group"), dict)
                    and task["group"].get("kind") == "build"
                    and task["group"].get("isDefault")]
        self.assertEqual(len(defaults), 1)
        task = defaults[0]
        self.assertEqual(task["label"], "Typst: Build thesis")
        self.assertEqual(task["args"], ["-I", "-B", "tools/project.py", "build", "thesis", "--strict"])
        chapter = next(t for t in tasks if t["label"] == "Typst: Build chapter")
        self.assertEqual(chapter["args"], ["-I", "-B", "tools/project.py", "chapter", "--file", "${file}"])
        for task in tasks:
            self.assertNotIn("--open", task["args"])
            self.assertEqual(task["command"], "${workspaceFolder}/.tools/portable/python/bin/python3")
            self.assertEqual(task["windows"]["command"], "${workspaceFolder}/.tools/portable/python/python.exe")
            self.assertEqual(task["windows"]["args"], task["args"])


if __name__ == "__main__":
    unittest.main()
