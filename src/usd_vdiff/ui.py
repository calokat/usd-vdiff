from typing import Any

from PySide6.QtCore import QModelIndex, Signal, Slot
from PySide6.QtGui import QColor, QStandardItem, QStandardItemModel
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QTableView,
    QTreeWidget,
    QTreeWidgetItem,
    QVBoxLayout,
    QWidget,
)

from usd_vdiff.prim_tree import ChangeKind, PrimTree

change_kind_labels = ["Unchanged", "Changed", "Added", "Deleted"]


class UI(QWidget):
    def __init__(self, pt1: PrimTree, pt2: PrimTree, parent=None):
        super().__init__()
        self.pt1 = pt1
        self.pt2 = pt2
        self.diff1 = DiffUI(pt1)
        self.diff2 = DiffUI(pt2)
        layout = QHBoxLayout()
        layout.addWidget(self.diff1)
        layout.addWidget(self.diff2)
        self.setLayout(layout)
        self.diff1.diffItemSelected.connect(self.onLeftDiffItemSelected)
        self.diff2.diffItemSelected.connect(self.onRightDiffItemSelected)

    @Slot(PrimTree)
    def onLeftDiffItemSelected(self, pt: PrimTree):
        if pt.change_kind == ChangeKind.CHANGED or pt.change_kind == ChangeKind.UNCHANGED:
            self.diff1.viewAttributes(pt)
            found_right = self.pt2.find_by_path(pt.path)
            if found_right:
                self.diff2.viewAttributes(found_right)
            else:
                self.diff2.clear_attrs()
        elif pt.change_kind == ChangeKind.DELETED:
            self.diff1.viewAttributes(pt)
            self.diff2.clear_attrs()

    @Slot(PrimTree)
    def onRightDiffItemSelected(self, pt: PrimTree):
        if pt.change_kind == ChangeKind.CHANGED or pt.change_kind == ChangeKind.UNCHANGED:
            self.diff2.viewAttributes(pt)
            found_left = self.pt1.find_by_path(pt.path)
            if found_left:
                self.diff1.viewAttributes(found_left)
            else:
                self.diff1.clear_attrs()
        elif pt.change_kind == ChangeKind.ADDED:
            self.diff2.viewAttributes(pt)
            self.diff1.clear_attrs()
class DiffUI(QWidget):
    diffItemSelected = Signal(PrimTree)
    def __init__(self, pt: PrimTree):
        super().__init__()
        self.tree = DiffTreeUI(pt)
        layout = QVBoxLayout()
        layout.addWidget(self.tree)
        self.attributes_area = AttributesAreaUI(pt)
        layout.addWidget(self.attributes_area)
        self.setLayout(layout)

        self.tree.currentItemChanged.connect(self.onCurrentItemChanged)

    def onCurrentItemChanged(self, curr: DiffTreeItemUI, prev: DiffTreeItemUI):
        if curr is not None:
            self.diffItemSelected.emit(curr.prim_tree)

    def viewAttributes(self, pt: PrimTree):
        self.attributes_area.update_attrs(pt)

    def clear_attrs(self):
        self.attributes_area.clear_attrs()
class DiffTreeUI(QTreeWidget):
    def __init__(self, pt: PrimTree):
        super().__init__()
        self.setColumnCount(3)
        self.setHeaderLabels(["Name", "Type", "Status"])
        items = [DiffTreeItemUI(pt)]
        self.insertTopLevelItems(0, items)
        self.expandAll()

class DiffTreeItemUI(QTreeWidgetItem):
    prim_tree: PrimTree
    def __init__(self, pt: PrimTree):
        super().__init__([pt.name, pt.typename, change_kind_labels[pt.change_kind.value]])
        self.prim_name = pt.name

        if pt.change_kind == ChangeKind.ADDED:
            self.setForeground(2, QColor("limegreen"))
        elif pt.change_kind == ChangeKind.DELETED:
            self.setForeground(2, QColor("red"))
        elif pt.change_kind == ChangeKind.CHANGED:
            self.setForeground(2, QColor("orange"))

        for child in pt.children:
            self.addChild(DiffTreeItemUI(child))
        self.prim_tree = pt

class AttributesAreaUI(QWidget):
    attributes: dict[str, Any]
    attribute_diffs: dict[str, ChangeKind]
    model: QStandardItemModel
    view: QTableView
    def __init__(self, pt: PrimTree):
        super().__init__()
        self.model = QStandardItemModel(self)
        self.attributes = {}
        self.attribute_diffs = {}
        self.view = QTableView(self)
        self.view.setModel(self.model)
        layout = QVBoxLayout()
        layout.addWidget(QLabel("Attributes"))
        layout.addWidget(self.view)
        self.setLayout(layout)

    def update_attrs(self, pt: PrimTree):
        self.attributes = pt.attributes
        self.attribute_diffs = pt.attribute_diffs

        self.clear_attrs()

        self.model.beginInsertRows(QModelIndex(), 0, len(self.attributes))
        for attr in self.attributes:
            item = QStandardItem(attr)
            change = self.attribute_diffs.get(attr, ChangeKind.UNCHANGED)
            if change == ChangeKind.ADDED:
                item.setForeground(QColor("limegreen"))
            elif change == ChangeKind.DELETED:
                item.setForeground(QColor("red"))
            elif change == ChangeKind.CHANGED:
                item.setForeground(QColor("orange"))
            self.model.appendRow([item, QStandardItem(str(self.attributes[attr]))])
        self.model.endInsertRows()
    def clear_attrs(self):
        self.model.setRowCount(0)
