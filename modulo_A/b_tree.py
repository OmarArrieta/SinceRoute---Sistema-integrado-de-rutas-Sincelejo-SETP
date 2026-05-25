from __future__ import annotations
from typing import Any, List, Optional


class BTreeNode:
    def __init__(self, t: int, leaf: bool = False):
        self.t = t
        self.leaf = leaf
        self.keys: List[int] = []
        self.values: List[List[Any]] = []
        self.children: List[BTreeNode] = []

    def insert_nf(self, key: int, val: Any) -> None:
        i = len(self.keys) - 1
        if self.leaf:
            while i >= 0 and key < self.keys[i]: i -= 1
            if i >= 0 and self.keys[i] == key:
                self.values[i].append(val)
            else:
                self.keys.insert(i + 1, key)
                self.values.insert(i + 1, [val])
        else:
            while i >= 0 and key < self.keys[i]: i -= 1
            i += 1
            if len(self.children[i].keys) == 2 * self.t - 1:
                self.split_child(i)
                if key > self.keys[i]: i += 1
            self.children[i].insert_nf(key, val)

    def split_child(self, i: int) -> None:
        t = self.t; y = self.children[i]
        z = BTreeNode(t, leaf=y.leaf)
        mid = y.keys[t - 1]
        z.keys = y.keys[t:]; z.values = y.values[t:]
        y.keys = y.keys[:t - 1]; y.values = y.values[:t - 1]
        if not y.leaf:
            z.children = y.children[t:]; y.children = y.children[:t]
        self.children.insert(i + 1, z)
        self.keys.insert(i, mid); self.values.insert(i, [])

    def traverse(self, res: List[int]) -> None:
        for i in range(len(self.keys)):
            if not self.leaf: self.children[i].traverse(res)
            res.append(self.keys[i])
        if not self.leaf: self.children[-1].traverse(res)

    def to_dict(self) -> dict:
        return {"keys": self.keys, "leaf": self.leaf,
                "children": [c.to_dict() for c in self.children]}


class BTree:
    def __init__(self, order: int = 3):
        self.t = order
        self.root: Optional[BTreeNode] = BTreeNode(order, leaf=True)

    def insert(self, key: int, val: Any) -> None:
        r = self.root
        if len(r.keys) == 2 * self.t - 1:
            s = BTreeNode(self.t, leaf=False)
            s.children.append(r); s.split_child(0)
            self.root = s
        self.root.insert_nf(key, val)

    def traverse(self) -> List[int]:
        res: List[int] = []
        if self.root: self.root.traverse(res)
        return res

    def height(self) -> int:
        n = self.root; h = 0
        while n and not n.leaf: h += 1; n = n.children[0]
        return h + 1

    def key_counts(self) -> list:
        """Retorna [{key, count}] recorriendo inorder las hojas"""
        result = []
        def walk(n):
            if n.leaf:
                for i, k in enumerate(n.keys):
                    result.append({"key": k, "count": len(n.values[i])})
            else:
                for i, child in enumerate(n.children):
                    walk(child)
        if self.root:
            walk(self.root)
        return result
