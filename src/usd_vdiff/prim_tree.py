from collections.abc import Generator
from enum import Enum
from typing import Any

from pxr import Sdf, Usd


class ChangeKind(Enum):
    UNCHANGED = 0
    CHANGED = 1
    ADDED = 2
    DELETED = 3


class PrimTree:
    name: str
    path: Sdf.Path
    children: list[PrimTree]
    typename: str
    change_kind: ChangeKind = ChangeKind.UNCHANGED
    attributes: dict[str, Any]
    attribute_diffs: dict[str, ChangeKind]

    def __init__(self, prim: Usd.Prim | None = None) -> None:
        self.children = []
        if prim is None:
            self.pseudo_root()
        else:
            self.name = prim.GetName()
            self.path = prim.GetPath()
            self.typename = prim.GetTypeName()
            self.children = []
            for child in prim.GetChildren():
                tree_child = PrimTree(child)
                self.children.append(tree_child)
            attrs = prim.GetAttributes()
            self.attributes = {a.GetName(): a.Get() for a in attrs}
            self.attribute_diffs = {}

    def pseudo_root(self) -> None:
        self.name = "/"
        self.path = Sdf.Path("/")
        self.typename = "ROOT"
        self.attributes = {}
        self.attribute_diffs = {}
        self.change_kind = ChangeKind.UNCHANGED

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
                    PrimTree._diff_attrs(el1, el2)

    @staticmethod
    def _diff_attrs(pt1: PrimTree, pt2: PrimTree):
        for attr in pt1.attributes:
            if attr in pt2.attributes and pt2.attributes[attr] != pt1.attributes[attr]:
                pt1.attribute_diffs[attr] = ChangeKind.CHANGED
                pt2.attribute_diffs[attr] = ChangeKind.CHANGED
            elif attr not in pt2.attributes:
                pt1.attribute_diffs[attr] = ChangeKind.DELETED
        for attr in pt2.attributes:
            if attr not in pt1.attributes:
                pt2.attribute_diffs[attr] = ChangeKind.ADDED

    def _propagate_change(self, change: ChangeKind):
        self.change_kind = change
        for c in self.children:
            c._propagate_change(change)
