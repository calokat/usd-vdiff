from PySide6.QtWidgets import QHBoxLayout, QWidget

from usd_vdiff.prim_tree import PrimTree
from usd_vdiff.usd_vdiff import create_qt_tree


class UI(QWidget):
    def __init__(self, pt1: PrimTree, pt2: PrimTree, parent=None):
        super().__init__()
        self.tree1 = create_qt_tree(pt1)
        self.tree2 = create_qt_tree(pt2)
        layout = QHBoxLayout()
        layout.addWidget(self.tree1)
        layout.addWidget(self.tree2)
        self.setLayout(layout)
