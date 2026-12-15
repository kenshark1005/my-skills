"""Look up given-name characters in the 2013 Table of General Standard Chinese Characters."""

import argparse
from pathlib import Path
import sys


DATA_PATH = Path(__file__).resolve().parents[1] / "references" / "tgh-2013.txt"


def load_index():
    lines = DATA_PATH.read_text(encoding="utf-8").splitlines()
    ordered = "".join(line for line in lines if line and not line.startswith("#"))
    if len(ordered) != 8105 or len(set(ordered)) != 8105:
        raise ValueError("字表不完整，请重新复制技能目录。")
    return {char: number for number, char in enumerate(ordered, start=1)}


def main():
    parser = argparse.ArgumentParser(description="核对名的用字是否收录于 2013 年《通用规范汉字表》。")
    parser.add_argument("names", nargs="+", help="只传名，多个候选用空格分开")
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace")
    index = load_index()
    missing = False
    for name in args.names:
        if not name.strip():
            parser.error("候选名不能为空。")
        items = []
        for char in name:
            number = index.get(char)
            if number is None:
                items.append(f"{char} 表外")
                missing = True
                continue
            level = "一级" if number <= 3500 else "二级" if number <= 6500 else "三级"
            items.append(f"{char} {level} {number:04d}")
        print(f"{name}　" + "，".join(items))
    return int(missing)


if __name__ == "__main__":
    raise SystemExit(main())
