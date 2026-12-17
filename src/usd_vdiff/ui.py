from dataclasses import dataclass
from typing import Any

from pxr.Sdf import Layer
from pxr.Usd import Stage
from PySide6.QtCore import (
    QModelIndex,
    Qt,
    Signal,
    Slot,
)
from PySide6.QtGui import QColor, QStandardItem, QStandardItemModel
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QListView,
    QTableView,
    QTreeWidget,
    QTreeWidgetItem,
    QVBoxLayout,
    QWidget,
)


@dataclass
class RecalcPrimTreePayload:
    active_layers: list[str]
    muted_layers: list[str]


from usd_vdiff.prim_tree import ChangeKind, PrimTree
from usd_vdiff.usd_vdiff import build_prim_tree

change_kind_labels = ["Unchanged", "Changed", "Added", "Deleted"]


class UI(QWidget):
    stage1: Stage
    stage2: Stage

    def __init__(self, stage1: Stage, stage2: Stage, parent=None):
        super().__init__()
        self.stage1 = stage1
        self.stage2 = stage2
        self.pt1 = build_prim_tree(stage1)
        self.pt2 = build_prim_tree(stage2)

        PrimTree.diff(self.pt1, self.pt2)

        self.diff1 = DiffUI(
            self.pt1, [l for l in stage1.GetLayerStack() if l != stage1.GetRootLayer()]
        )
        self.diff2 = DiffUI(
            self.pt2, [l for l in stage2.GetLayerStack() if l != stage2.GetRootLayer()]
        )
        layout = QHBoxLayout()
        layout.addWidget(self.diff1)
        layout.addWidget(self.diff2)
        self.setLayout(layout)
        self.diff1.diffItemSelected.connect(self.onLeftDiffItemSelected)
        self.diff2.diffItemSelected.connect(self.onRightDiffItemSelected)

        self.diff1.recalc_prim_tree.connect(self.on_recalc_left_tree)
        self.diff2.recalc_prim_tree.connect(self.on_recalc_right_tree)

    @Slot(PrimTree)
    def onLeftDiffItemSelected(self, pt: PrimTree):
        if (
            pt.change_kind == ChangeKind.CHANGED
            or pt.change_kind == ChangeKind.UNCHANGED
        ):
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
        if (
            pt.change_kind == ChangeKind.CHANGED
            or pt.change_kind == ChangeKind.UNCHANGED
        ):
            self.diff2.viewAttributes(pt)
            found_left = self.pt1.find_by_path(pt.path)
            if found_left:
                self.diff1.viewAttributes(found_left)
            else:
                self.diff1.clear_attrs()
        elif pt.change_kind == ChangeKind.ADDED:
            self.diff2.viewAttributes(pt)
            self.diff1.clear_attrs()

    def on_recalc_left_tree(self, payload: RecalcPrimTreePayload):
        self.stage1.MuteAndUnmuteLayers(payload.muted_layers, payload.active_layers)
        new_tree = build_prim_tree(self.stage1)
        PrimTree.diff(new_tree, self.pt2)
        self.diff1.tree.reset_data(new_tree)
        self.diff2.tree.reset_data(self.pt2)

    def on_recalc_right_tree(self, payload: RecalcPrimTreePayload):
        self.stage2.MuteAndUnmuteLayers(payload.muted_layers, payload.active_layers)
        new_tree = build_prim_tree(self.stage2)
        PrimTree.diff(self.pt1, new_tree)
        self.diff2.tree.reset_data(new_tree)
        self.diff1.tree.reset_data(self.pt1)


class DiffUI(QWidget):
    diffItemSelected = Signal(PrimTree)
    recalc_prim_tree = Signal(RecalcPrimTreePayload)

    def __init__(self, pt: PrimTree, layers: list[Layer]):
        super().__init__()
        self.tree = DiffTreeUI(pt)
        layout = QVBoxLayout()
        layersLayout = QVBoxLayout()
        layersLayout.addWidget(QLabel("Layers"))
        layers_ui = LayersUI(layers)
        layersLayout.addWidget(layers_ui)

        layout.addLayout(layersLayout)

        layout.addWidget(self.tree)
        self.attributes_area = AttributesAreaUI(pt)
        layout.addWidget(self.attributes_area)
        self.setLayout(layout)

        self.tree.currentItemChanged.connect(self.onCurrentItemChanged)
        layers_ui.recalc_prim_tree.connect(self.recalc_prim_tree)

    def onCurrentItemChanged(self, curr: DiffTreeItemUI, prev: DiffTreeItemUI):
        if curr is not None:
            self.diffItemSelected.emit(curr.prim_tree)

    def viewAttributes(self, pt: PrimTree):
        self.attributes_area.update_attrs(pt)

    def clear_attrs(self):
        self.attributes_area.clear_attrs()

    def on_recalc_prim_tree(self, payload: RecalcPrimTreePayload):
        self.recalc_prim_tree.emit(payload)


class DiffTreeUI(QTreeWidget):
    def __init__(self, pt: PrimTree):
        super().__init__()
        self.setColumnCount(3)
        self.setHeaderLabels(["Name", "Type", "Status"])
        items = [DiffTreeItemUI(pt)]
        self.insertTopLevelItems(0, items)
        self.expandAll()

    def reset_data(self, pt: PrimTree):
        self.clear()
        self.insertTopLevelItems(0, [DiffTreeItemUI(pt)])
        self.expandAll()


class DiffTreeItemUI(QTreeWidgetItem):
    prim_tree: PrimTree

    def __init__(self, pt: PrimTree):
        super().__init__(
            [pt.name, pt.typename, change_kind_labels[pt.change_kind.value]]
        )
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


class LayersUI(QWidget):
    layers: list[tuple[str, bool]]
    model: QStandardItemModel
    view: QListView
    recalc_prim_tree = Signal(RecalcPrimTreePayload)

    def __init__(self, layers: list[Layer]):
        super().__init__()
        self.model = QStandardItemModel(self)
        for l in layers:
            item = QStandardItem()
            item.setText(l.GetDisplayName())
            item.setCheckable(True)
            item.setCheckState(Qt.CheckState.Checked)
            self.model.appendRow(item)
        self.view = QListView()
        self.view.setModel(self.model)
        layout = QVBoxLayout()
        layout.addWidget(self.view)
        self.model.itemChanged.connect(self._layer_checked)
        self.setLayout(layout)

    def _layer_checked(self, item: QStandardItem):
        still_checked = [
            self.model.item(row).text()
            for row in range(self.model.rowCount())
            if self.model.item(row).checkState() == Qt.CheckState.Checked
        ]
        unchecked = [
            self.model.item(row).text()
            for row in range(self.model.rowCount())
            if self.model.item(row).checkState() != Qt.CheckState.Checked
        ]
        self.recalc_prim_tree.emit(
            RecalcPrimTreePayload(active_layers=still_checked, muted_layers=unchecked)
        )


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
