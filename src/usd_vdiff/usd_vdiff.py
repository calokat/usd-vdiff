from pxr import Usd
from PySide6.QtWidgets import QTreeWidget

from usd_vdiff.prim_tree import PrimTree


def build(file_path: str) -> PrimTree:
    stage = Usd.Stage.Open(file_path)
    default_root = stage.GetDefaultPrim()
    return _build(default_root)


def _build(current_prim: Usd.Prim) -> PrimTree:
    pt = PrimTree(current_prim)
    return pt


def create_qt_tree(prim_tree: PrimTree) -> QTreeWidget:
    tree = QTreeWidget()
    tree.setColumnCount(3)
    tree.setHeaderLabels(["Name", "Type", "Status"])

    items = [prim_tree.to_tree_widget_data()]

    tree.insertTopLevelItems(0, items)

    tree.expandAll()

    tree.setSty
    return tree
