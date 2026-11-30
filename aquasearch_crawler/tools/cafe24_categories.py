"""
Cafe24 사이트의 분류 트리를 출력한다. sites.py 의 categories 를 채울 때 사용.

사용법:
    python -m tools.cafe24_categories https://healingaqua.co.kr
"""

import sys

from platforms.cafe24 import fetch_categories


def print_tree(categories, parent=1, depth=0):
    for category in categories:
        if category["parent_cate_no"] != parent:
            continue

        print(f"{'    ' * depth}{category['cate_no']:>6}  {category['name']}")
        print_tree(categories, category["cate_no"], depth + 1)


def main():
    if len(sys.argv) < 2:
        print("사용법: python -m tools.cafe24_categories <사이트 주소>")
        return

    print_tree(fetch_categories(sys.argv[1]))


if __name__ == "__main__":
    main()
