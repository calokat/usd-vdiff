from pxr import Usd

from usd_vdiff.prim_tree import PrimTree


def build(file_path: str) -> PrimTree:
    stage = Usd.Stage.Open(file_path)
    default_root = stage.GetDefaultPrim()
    return PrimTree(default_root)
