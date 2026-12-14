from collections.abc import Generator
from enum import Enum
from typing import Any

from pxr import Sdf, Usd
from PySide6.QtGui import QColor
from PySide6.QtWidgets import QTreeWidgetItem


class ChangeKind(Enum):
    UNCHANGED = 0
    CHANGED = 1
    ADDED = 2
    DELETED = 3


change_kind_labels = ["Unchanged", "Changed", "Added", "Deleted"]


class PrimTree:
    name: str
    path: Sdf.Path
    children: list[PrimTree]
    typename: str
    change_kind: ChangeKind = ChangeKind.UNCHANGED
    attributes: dict[str, Any]

    def __init__(self, prim: Usd.Prim) -> None:
        self.name = prim.GetName()
        self.path = prim.GetPath()
        self.typename = prim.GetTypeName()
        self.children = []
        for child in prim.GetChildren():
            tree_child = PrimTree(child)
            self.children.append(tree_child)
        attrs = prim.GetAttributes()
        self.attributes = {a.GetName(): a.Get() for a in attrs}

    def __iter__(self) -> Generator[PrimTree]:
        yield self
        for c in self.children:
            yield from c

    def find_by_path(self, p: Sdf.Path):
        if self.path == p:
            return self
        elif str(p).startswith(str(self.path)):
            for c in self.children:
                found = c.find_by_path(p)
                if found:
                    return found
        return None

    def to_tree_widget_data(self) -> QTreeWidgetItem:
        result = QTreeWidgetItem(
            [self.name, self.typename, change_kind_labels[self.change_kind.value]]
        )
        if self.change_kind == ChangeKind.ADDED:
            result.setForeground(2, QColor("limegreen"))
        elif self.change_kind == ChangeKind.DELETED:
            result.setForeground(2, QColor("red"))
        elif self.change_kind == ChangeKind.CHANGED:
            result.setForeground(2, QColor("orange"))
        for child in self.children:
            result.addChild(child.to_tree_widget_data())
        return result

    @staticmethod
    def diff(pt1: PrimTree, pt2: PrimTree):
        PrimTree._propagate_change(pt1, ChangeKind.DELETED)
        PrimTree._propagate_change(pt2, ChangeKind.ADDED)
        for el1 in pt1:
            el2 = pt2.find_by_path(el1.path)
            if el2:
                if el1.attributes == el2.attributes:
                    el1.change_kind = ChangeKind.UNCHANGED
                    el2.change_kind = ChangeKind.UNCHANGED
                else:
                    el1.change_kind = ChangeKind.CHANGED
                    el2.change_kind = ChangeKind.CHANGED

    def _propagate_change(self, change: ChangeKind):
        self.change_kind = change
        for c in self.children:
            c._propagate_change(change)
