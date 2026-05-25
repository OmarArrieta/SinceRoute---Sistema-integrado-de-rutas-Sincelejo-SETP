from __future__ import annotations
from typing import Any, Dict, List, Optional


class BPlusNode:
    def __init__(self, leaf: bool = False):
        self.leaf = leaf
        self.keys: List[int] = []
        self.values: List[List[Any]] = []
        self.children: List[BPlusNode] = []
        self.next: Optional[BPlusNode] = None
        self.parent: Optional[BPlusNode] = None


class BPlusTree:
    def __init__(self, order: int = 4):
        self.order = order
        self.max_keys = order - 1
        self.root = BPlusNode(leaf=True)

    def _find_leaf(self, key: int) -> BPlusNode:
        n = self.root
        while not n.leaf:
            i = 0
            while i < len(n.keys) and key >= n.keys[i]: i += 1
            n = n.children[i]
        return n

    def insert(self, key: int, val: Any) -> None:
        leaf = self._find_leaf(key)
        i = 0
        while i < len(leaf.keys) and leaf.keys[i] < key: i += 1
        if i < len(leaf.keys) and leaf.keys[i] == key:
            leaf.values[i].append(val)
        else:
            leaf.keys.insert(i, key); leaf.values.insert(i, [val])
        if len(leaf.keys) > self.max_keys:
            self._split_leaf(leaf)

    def _split_leaf(self, leaf: BPlusNode) -> None:
        mid = (len(leaf.keys) + 1) // 2
        r = BPlusNode(leaf=True); r.parent = leaf.parent
        r.keys = leaf.keys[mid:]; r.values = leaf.values[mid:]
        r.next = leaf.next; leaf.next = r
        leaf.keys = leaf.keys[:mid]; leaf.values = leaf.values[:mid]
        self._ins_parent(leaf, r.keys[0], r)

    def _ins_parent(self, left: BPlusNode, key: int, right: BPlusNode) -> None:
        if left.parent is None:
            nr = BPlusNode(leaf=False); nr.keys = [key]; nr.children = [left, right]
            left.parent = right.parent = nr; self.root = nr; return
        p = left.parent; pos = p.children.index(left)
        p.keys.insert(pos, key); p.children.insert(pos + 1, right); right.parent = p
        if len(p.keys) > self.max_keys: self._split_internal(p)

    def _split_internal(self, node: BPlusNode) -> None:
        mid = len(node.keys) // 2; prom = node.keys[mid]
        r = BPlusNode(leaf=False); r.parent = node.parent
        r.keys = node.keys[mid + 1:]; r.children = node.children[mid + 1:]
        node.keys = node.keys[:mid]; node.children = node.children[:mid + 1]
        for c in r.children: c.parent = r
        self._ins_parent(node, prom, r)

    def range_search(self, mn: int, mx: int) -> List[Dict[str, Any]]:
        if mn > mx: mn, mx = mx, mn
        leaf = self._find_leaf(mn); res = []
        while leaf:
            for i, k in enumerate(leaf.keys):
                if k > mx: return res
                if k >= mn:
                    for v in leaf.values[i]: res.append({"clave": k, "valor": v})
            leaf = leaf.next
        return res

    def leaves_summary(self) -> List[Dict[str, Any]]:
        n = self.root
        while not n.leaf: n = n.children[0]
        res = []
        while n:
            for i, k in enumerate(n.keys):
                res.append({"key": k, "count": len(n.values[i])})
            n = n.next
        return res

    def fastest_n(self, n: int) -> List[Any]:
        res = []; leaf = self.root
        while not leaf.leaf: leaf = leaf.children[0]
        while leaf and len(res) < n:
            for vals in leaf.values:
                for v in vals:
                    if len(res) < n: res.append(v)
                    else: return res
            leaf = leaf.next
        return res
