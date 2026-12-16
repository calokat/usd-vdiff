from pxr import Usd

from usd_vdiff.prim_tree import PrimTree


def build(file_path: str) -> PrimTree:
    stage = Usd.Stage.Open(file_path)
    if stage.HasDefaultPrim():
        return PrimTree(stage.GetDefaultPrim())
    root_tree = PrimTree()
    children: list[Usd.Prim] = stage.GetPseudoRoot().GetChildren()
    for prim in children:
        root_tree.children.append(PrimTree(prim))
    return root_tree
