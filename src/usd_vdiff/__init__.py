import argparse
import sys

from PySide6.QtWidgets import QApplication

from usd_vdiff.prim_tree import PrimTree
from usd_vdiff.ui import UI
from usd_vdiff.usd_vdiff import build


def main() -> None:
    app = QApplication(sys.argv)

    parser = argparse.ArgumentParser(
        prog="USD Visual Diff",
        description="Visualizes the differences between two USD stages",
    )
    parser.add_argument("file1")
    parser.add_argument("file2")

    parsed = parser.parse_args()

    tree1 = build(parsed.file1)
    tree2 = build(parsed.file2)

    PrimTree.diff(tree1, tree2)

    ui = UI(tree1, tree2)
    ui.show()
    sys.exit(app.exec())
