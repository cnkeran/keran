"""Manage the project directories with only the Python standard library."""
import argparse
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "projects"
AREAS = ("apps", "automation", "data", "research")
SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")


def create(root, area, slug, title):
    if area not in AREAS or not SLUG.fullmatch(slug):
        raise ValueError("项目标识只能用小写英文、数字和分隔用的连字符")
    if root.is_symlink() or (root / area).is_symlink():
        raise ValueError("分类路径不能为符号链接")
    path = root / area / slug
    path.mkdir(exist_ok=False)
    (path / "README.md").write_text(
        f"# {title or slug}\n\n## 目标与验收标准\n\n## 输入与交付物\n\n"
        "## 使用步骤与依赖\n\n## 验证方法与结果\n", encoding="utf-8"
    )
    return path


def projects(root):
    if root.is_symlink():
        raise ValueError("项目根目录不能为符号链接")
    for area in AREAS:
        folder = root / area
        if folder.is_symlink() or not (folder / "README.md").is_file():
            raise ValueError(f"检查分类目录及说明文件：{area}")
        for path in sorted(folder.iterdir()):
            if path.name == "README.md":
                continue
            if path.is_symlink() or not path.is_dir() or not SLUG.fullmatch(path.name):
                raise ValueError(f"无效的项目目录：{path}")
            readme = path / "README.md"
            if readme.is_symlink() or not readme.is_file():
                raise ValueError(f"缺少项目说明：{path}")
            title = readme.read_text(encoding="utf-8").strip().split("\n")[0]
            if not title.startswith("# ") or not title[2:].strip():
                raise ValueError(f"缺少一级标题：{readme}")
            yield path.relative_to(root.parent), title[2:]


def main():
    parser = argparse.ArgumentParser(description="管理工作区项目")
    commands = parser.add_subparsers(dest="command", required=True)
    new = commands.add_parser("new", help="新建项目")
    new.add_argument("area", choices=AREAS)
    new.add_argument("slug")
    new.add_argument("--title")
    commands.add_parser("list", help="列出项目")
    commands.add_parser("check", help="检查项目目录和说明文件")
    args = parser.parse_args()
    try:
        if args.command == "new":
            print(create(ROOT, args.area, args.slug, args.title))
            return
        entries = list(projects(ROOT))
        if args.command == "list":
            for path, title in entries:
                print(f"{path}  {title}")
        print(f"已检查 {len(AREAS)} 个分类，{len(entries)} 个项目")
    except (OSError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
