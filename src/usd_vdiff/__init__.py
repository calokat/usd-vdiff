import argparse
import sys

from pxr import Usd
from PySide6.QtWidgets import QApplication

from usd_vdiff.prim_tree import PrimTree
from usd_vdiff.ui import UI


def main() -> None:
    app = QApplication(sys.argv)

    parser = argparse.ArgumentParser(
        prog="USD Visual Diff",
        description="Visualizes the differences between two USD stages",
    )
    parser.add_argument("file1")
    parser.add_argument("file2")

    parsed_args = parser.parse_args()

    stage1 = Usd.Stage.Open(parsed_args.file1)
    stage2 = Usd.Stage.Open(parsed_args.file2)

    ui = UI(stage1, stage2)
    ui.show()
    sys.exit(app.exec())
