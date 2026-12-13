import tempfile
import unittest
from pathlib import Path

from workspace import AREAS, create, projects


class WorkspaceTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name) / "projects"
        for area in AREAS:
            folder = self.root / area
            folder.mkdir(parents=True)
            (folder / "README.md").write_text(f"# {area}")

    def test_create_and_list(self):
        for area in AREAS:
            create(self.root, area, "report-2", "月报")
        self.assertEqual(list(projects(self.root)), [
            (Path("projects", area, "report-2"), "月报") for area in AREAS
        ])

    def test_no_overwrite(self):
        path = create(self.root, "apps", "demo", "原项目")
        with self.assertRaises(FileExistsError):
            create(self.root, "apps", "demo", "新项目")
        self.assertIn("原项目", (path / "README.md").read_text())

    def test_invalid_path(self):
        for slug in ("../escape", "", "/tmp/test", "a/b", "a--b"):
            with self.assertRaises(ValueError):
                create(self.root, "apps", slug, None)

    def test_missing_readme(self):
        (self.root / "research" / "sample").mkdir()
        with self.assertRaises(ValueError):
            list(projects(self.root))

    def test_symlink(self):
        (self.root / "apps" / "link").symlink_to(self.root / "data")
        with self.assertRaises(ValueError):
            list(projects(self.root))
