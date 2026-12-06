"""Preview the local file-scope checks for a coding-task handoff."""

import argparse
import json
from pathlib import Path


MINIMUM_DENY_PATHS = ("~/.claude", "~/.codex/auth.json", "~/.ssh")


def load_deny_paths(filename):
    """必须成功读取名单；文件可扩充，但不能删掉内置的最小保护范围。"""
    entries = []
    for number, line in enumerate(Path(filename).expanduser().read_text(
            encoding="utf-8-sig").splitlines(), 1):
        path = line.strip()
        if not path or path.startswith("#"):
            continue
        if not (path.startswith("~/") or Path(path).is_absolute()):
            raise ValueError(f"第 {number} 行只接受 ~/... 或绝对路径：{path}")
        entries.append(path)
    return list(dict.fromkeys((*MINIMUM_DENY_PATHS, *entries)))


def check_deny_conflicts(deny_paths, cwd, add_dirs):
    """解析路径后双向比较；不存在的名单项也必须保留并参与检查。"""
    roots = [("--cwd", cwd), *(("--add-dir", Path(path)) for path in add_dirs)]
    for path in deny_paths:
        denied = Path(path).expanduser().resolve()
        for flag, root in roots:
            if denied.is_relative_to(root) or root.is_relative_to(denied):
                raise ValueError(f"禁止访问路径 {path} 与 {flag} {root} 互相包含，拒绝派单")


def safe_root(value):
    try:
        root = Path(value).expanduser().resolve(strict=True)
    except (OSError, RuntimeError) as exc:
        raise argparse.ArgumentTypeError("目录不存在或无法读取") from exc
    if not root.is_dir():
        raise argparse.ArgumentTypeError("请选择目录")
    return root


def main():
    parser = argparse.ArgumentParser(description="预览本地交接的文件权限范围")
    parser.add_argument("--tier", required=True, choices=("read", "write"))
    parser.add_argument("--cwd", required=True, type=safe_root)
    parser.add_argument("--add-dir", action="append", type=safe_root, default=[])
    parser.add_argument("--deny-file", type=Path, default=Path(__file__).with_name("deny-paths.txt"))
    args = parser.parse_args()
    try:
        deny_paths = load_deny_paths(args.deny_file)
        check_deny_conflicts(deny_paths, args.cwd, args.add_dir)
    except (OSError, RuntimeError, ValueError) as exc:
        parser.error(str(exc))
    print(json.dumps({"tier": args.tier, "workspace": str(args.cwd),
                      "additional_roots": [str(path) for path in args.add_dir],
                      "denied_paths": deny_paths}, ensure_ascii=True, indent=2))


if __name__ == "__main__":
    main()
