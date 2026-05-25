import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from typing import List, Optional
from models import Node


class AVLNode:
    def __init__(self, key: str, value: Node):
        self.key = key
        self.value = value
        self.left: Optional['AVLNode'] = None
        self.right: Optional['AVLNode'] = None
        self.height: int = 1
        self.balance: int = 0


class AVLTree:
    def __init__(self):
        self.root: Optional[AVLNode] = None

    def _h(self, n): return n.height if n else 0
    def _bf(self, n): return self._h(n.left) - self._h(n.right)

    def _upd(self, n):
        n.height = 1 + max(self._h(n.left), self._h(n.right))
        n.balance = self._bf(n)

    def _rr(self, y):
        x = y.left; y.left = x.right; x.right = y
        self._upd(y); self._upd(x); return x

    def _rl(self, x):
        y = x.right; x.right = y.left; y.left = x
        self._upd(x); self._upd(y); return y

    def _rebal(self, n):
        self._upd(n)
        if n.balance > 1:
            if self._bf(n.left) < 0:
                n.left = self._rl(n.left)
            return self._rr(n)
        if n.balance < -1:
            if self._bf(n.right) > 0:
                n.right = self._rr(n.right)
            return self._rl(n)
        return n

    def _ins(self, n, key, val):
        if not n: return AVLNode(key, val)
        if key < n.key: n.left = self._ins(n.left, key, val)
        elif key > n.key: n.right = self._ins(n.right, key, val)
        else: n.value = val; return n
        return self._rebal(n)

    def insert(self, key: str, value: Node) -> None:
        self.root = self._ins(self.root, key, value)

    def search(self, key: str) -> Optional[Node]:
        n = self.root
        while n:
            if key == n.key: return n.value
            n = n.left if key < n.key else n.right
        return None

    def filter_by_type(self, tipo: str) -> List[Node]:
        return [n.value for n in self.inorder_nodes() if n.value.tipo == tipo]

    def inorder_nodes(self) -> List[AVLNode]:
        res = []
        def walk(n):
            if not n: return
            walk(n.left); res.append(n); walk(n.right)
        walk(self.root)
        return res

    def inorder_list(self) -> List[str]:
        return [n.key for n in self.inorder_nodes()]

    def verify_balance(self) -> bool:
        def chk(n):
            if not n: return True
            return abs(self._bf(n)) <= 1 and chk(n.left) and chk(n.right)
        return chk(self.root)

    def to_dict(self, n: Optional[AVLNode]) -> Optional[dict]:
        if not n: return None
        return {"key": n.key, "balance": n.balance, "height": n.height,
                "left": self.to_dict(n.left), "right": self.to_dict(n.right)}
