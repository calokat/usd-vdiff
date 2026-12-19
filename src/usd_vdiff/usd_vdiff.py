from pxr import Usd

from usd_vdiff.prim_tree import PrimTree


def build_prim_tree(stage: Usd.Stage) -> PrimTree:
    if stage.HasDefaultPrim():
        return PrimTree(stage.GetDefaultPrim())
    root_tree = PrimTree(None)
    children: list[Usd.Prim] = stage.GetPseudoRoot().GetChildren()
    for prim in children:
        root_tree.children.append(PrimTree(prim))
    return root_tree
