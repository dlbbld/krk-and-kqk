"""Generic exhaustive game-graph engine (harness v4).

Knows nothing about chess or the method. An adapter supplies:
  starts()            -> list of start keys (hashable, usually int)
  expand(key)         -> Expansion
  board(key)          -> hashable board identity INCLUDING side to move
                         (the repetition unit: piece placement + side to move)
  describe(key)       -> dict (fen, memory, ...) for witnesses
  edge_text(key, lab) -> human text for an edge label

The engine builds the graph of FULL states (board + side to move + method
memory) reachable from every start, exploring every permitted White candidate
and every legal Black reply. It then derives, for every node and every start:
  * failure terminals reachable (gap, stalemate, queen lost, harness error)
  * memory cycles (a full state that can repeat => unbounded play / repetition)
  * board repetitions on actual board identity, both sides to move, across
    different method memories: second occurrence (informational) vs third
    occurrence (claimable threefold => possible draw => failure)
  * fifty-move limit: a line on which White would have to play move 51
  * longest mating line L (White moves, including the mating move)
  * audit flags attached to nodes/edges by the adapter (DEEP RED, (*) counts, ...)
"""

from array import array
from collections import deque
from dataclasses import dataclass, field
from typing import Any, List, Optional

# Terminal child codes (negative ids)
MATE, STALEMATE, QUEEN_LOST = -1, -2, -3
TERMINAL_NAMES = {MATE: "mate", STALEMATE: "stalemate", QUEEN_LOST: "queen lost"}

# Flag bits. FAILURE flags make a start fail; AUDIT flags are counted separately.
F_GAP = 1 << 0          # labelled instruction gap (missing move)
F_STALEMATE = 1 << 1
F_QUEEN_LOST = 1 << 2
F_CYCLE = 1 << 3        # full state (board + memory) can repeat
F_THREEFOLD = 1 << 4    # some board can occur a third time on one line
F_FIFTY = 1 << 5        # a line reaches White's 51st move (claimable fifty-move draw)
F_ERROR = 1 << 6        # harness/adapter exception: run incomplete
F_DEEPRED = 1 << 8      # rule continuation needs a Black move but White's move ended the game
F_STAR = 1 << 9         # (*) rule supplied 0 or >1 moves
F_EXIT = 1 << 10        # phase left without its stated exit state
F_MATECLAIM = 1 << 11   # rule says "This is mate"/exit mate but result is not mate
F_SECOND = 1 << 12      # some board can occur a second time (informational)
F_INFO = 1 << 13        # adapter-specific informational flag
FAILURE_MASK = F_GAP | F_STALEMATE | F_QUEEN_LOST | F_CYCLE | F_THREEFOLD | F_FIFTY | F_ERROR
FLAG_NAMES = {F_GAP: "instruction gap", F_STALEMATE: "stalemate", F_QUEEN_LOST: "queen lost",
              F_CYCLE: "memory cycle", F_THREEFOLD: "claimable threefold repetition",
              F_FIFTY: "fifty-move limit", F_ERROR: "harness error", F_DEEPRED: "DEEP RED mismatch",
              F_STAR: "(*) one-move claim violated", F_EXIT: "exit state not met",
              F_MATECLAIM: "stated mate not achieved", F_SECOND: "second board occurrence",
              F_INFO: "informational"}
FIFTY_WHITE_MOVES = 50  # with clock 0 at the start, White's 51st move is preceded by 100 plies


@dataclass
class Edge:
    label: int                 # adapter-defined small int (move code)
    child: Any                 # child key, or MATE / STALEMATE / QUEEN_LOST
    flags: int = 0
    note: str = ""


@dataclass
class Expansion:
    side: str                  # "W" or "B"
    rule: Optional[str] = None
    flags: int = 0             # node-level flags (F_GAP, F_STAR, F_ERROR, ...)
    note: str = ""
    edges: List[Edge] = field(default_factory=list)


class Graph:
    def __init__(self, adapter, log=print, progress_every=200000):
        self.ad = adapter
        self.log = log
        self.progress_every = progress_every
        self.ids = {}
        self.keys = []
        self.side = bytearray()          # 0 = White, 1 = Black
        self.rule = []                   # rule label per node (None for Black)
        self.own = array("l")            # own flags (node flags | edge flags)
        self.off = array("l")
        self.cnt = array("l")
        self.child = array("l")
        self.label = array("l")
        self.parent = array("l")         # BFS parent (first discovery) for witness lines
        self.parent_edge = array("l")
        self.esrc = array("l")           # source node of each edge
        self.node_note = {}
        self.edge_note = {}              # edge index -> note
        self.edge_flag = {}              # edge index -> flags
        self.starts = []

    # ------------------------------------------------------------ building
    def _id(self, key, parent, pedge, q):
        i = self.ids.get(key)
        if i is None:
            i = len(self.keys)
            self.ids[key] = i
            self.keys.append(key)
            self.parent.append(parent)
            self.parent_edge.append(pedge)
            q.append(i)
        return i

    def build(self):
        q = deque()
        for k in self.ad.starts():
            self.starts.append(self._id(k, -1, -1, q))
        self.log(f"starts: {len(self.starts)}")
        expanded = 0
        while q:
            i = q.popleft()
            # nodes are expanded in id order (BFS), so per-node arrays stay aligned
            assert i == expanded
            key = self.keys[i]
            try:
                ex = self.ad.expand(key)
            except Exception as e:  # never hide: mark node, keep going, run is incomplete
                ex = Expansion(side="?", flags=F_ERROR, note=f"{type(e).__name__}: {e}")
            self.side.append(1 if ex.side == "B" else 0)
            self.rule.append(ex.rule)
            flags = ex.flags
            if ex.note:
                self.node_note[i] = ex.note
            self.off.append(len(self.child))
            self.cnt.append(len(ex.edges))
            for e in ex.edges:
                eidx = len(self.child)
                if isinstance(e.child, int) and e.child < 0 and e.child in TERMINAL_NAMES:
                    c = e.child
                    if c == STALEMATE:
                        flags |= F_STALEMATE
                    elif c == QUEEN_LOST:
                        flags |= F_QUEEN_LOST
                else:
                    c = self._id(e.child, i, eidx, q)
                self.child.append(c)
                self.label.append(e.label)
                self.esrc.append(i)
                if e.flags:
                    self.edge_flag[eidx] = e.flags
                    flags |= e.flags
                if e.note:
                    self.edge_note[eidx] = e.note
            self.own.append(flags)
            expanded += 1
            if expanded % self.progress_every == 0:
                self.log(f"expanded {expanded} nodes, queue {len(q)}")
        self.n = len(self.keys)
        self.log(f"graph built: {self.n} nodes, {len(self.child)} edges")

    def children(self, i):
        o = self.off[i]
        return self.child[o:o + self.cnt[i]]

    # ------------------------------------------------------------ SCC (iterative Tarjan)
    @staticmethod
    def tarjan(n, succ):
        """succ(v) -> iterable of successor ids (>=0). Returns (comp id per node, list of comps
        in emission order = reverse topological order: successors' components come first)."""
        index = array("l", [-1]) * n
        low = array("l", [0]) * n
        onstack = bytearray(n)
        comp = array("l", [-1]) * n
        stack, comps = [], []
        counter = 0
        for root in range(n):
            if index[root] != -1:
                continue
            work = [(root, iter(succ(root)))]
            index[root] = low[root] = counter
            counter += 1
            stack.append(root)
            onstack[root] = 1
            while work:
                v, it = work[-1]
                advanced = False
                for w in it:
                    if index[w] == -1:
                        index[w] = low[w] = counter
                        counter += 1
                        stack.append(w)
                        onstack[w] = 1
                        work.append((w, iter(succ(w))))
                        advanced = True
                        break
                    elif onstack[w]:
                        if index[w] < low[v]:
                            low[v] = index[w]
                if advanced:
                    continue
                work.pop()
                if work:
                    u = work[-1][0]
                    if low[v] < low[u]:
                        low[u] = low[v]
                if low[v] == index[v]:
                    c = []
                    while True:
                        w = stack.pop()
                        onstack[w] = 0
                        comp[w] = len(comps)
                        c.append(w)
                        if w == v:
                            break
                    comps.append(c)
        return comp, comps

    # ------------------------------------------------------------ analysis
    def analyse(self):
        n = self.n
        succ = lambda v: [c for c in self.children(v) if c >= 0]
        self.log("full-state SCCs ...")
        comp, comps = self.tarjan(n, succ)
        self.comp, self.comps = comp, comps
        cyc = 0
        for c in comps:
            if len(c) > 1 or (c[0] in succ(c[0])):
                for v in c:
                    self.own[v] |= F_CYCLE
                    cyc += 1
        self.log(f"nodes on memory cycles: {cyc}")
        self._repetitions()
        self._propagate()

    def _repetitions(self):
        """Board repetitions on actual board identity (both sides to move), across memories."""
        n = self.n
        bid = {}
        board_of = array("l", [0]) * n
        for v in range(n):
            b = self.ad.board(self.keys[v])
            board_of[v] = bid.setdefault(b, len(bid))
        self.board_of = board_of
        nb = len(bid)
        self.log(f"distinct boards (incl. side to move): {nb}")
        badj = [set() for _ in range(nb)]
        for v in range(n):
            bv = board_of[v]
            for c in self.children(v):
                if c >= 0:
                    badj[bv].add(board_of[c])
        bcomp, bcomps = self.tarjan(nb, lambda b: badj[b])
        nodes_of_bcomp = {}
        for v in range(n):
            bc = bcomp[board_of[v]]
            b = bcomps[bc]
            if len(b) > 1 or (b[0] in badj[b[0]]):
                nodes_of_bcomp.setdefault(bc, []).append(v)
        self.log(f"non-trivial board SCCs: {len(nodes_of_bcomp)}; largest has "
                 f"{max((len(bcomps[c]) for c in nodes_of_bcomp), default=0)} boards / "
                 f"{max((len(x) for x in nodes_of_bcomp.values()), default=0)} nodes")
        self.repeat_maps = {}   # node -> {board: max occurrences on a path from node}
        second = third = 0
        for bc, nodes in nodes_of_bcomp.items():
            inset = set(v for v in nodes if not (self.own[v] & F_CYCLE))
            # induced DAG (memory-cycle nodes excluded: starts reaching them already fail)
            indeg = {v: 0 for v in inset}
            for v in inset:
                for c in self.children(v):
                    if c in inset:
                        indeg[c] += 1
            order = [v for v in inset if indeg[v] == 0]
            k = 0
            while k < len(order):
                v = order[k]
                k += 1
                for c in self.children(v):
                    if c in inset:
                        indeg[c] -= 1
                        if indeg[c] == 0:
                            order.append(c)
            assert len(order) == len(inset), "induced subgraph not acyclic"
            # v4: only boards with >= 2 nodes in this induced DAG can repeat on a line; maps track
            # only those boards (exact, smaller). Other nodes get empty maps.
            per_board = {}
            for v in inset:
                per_board[board_of[v]] = per_board.get(board_of[v], 0) + 1
            multi = {b for b, x in per_board.items() if x >= 2}
            if len(nodes_of_bcomp[bc]) >= 10000:
                self.log(f"  large board SCC: {len(nodes_of_bcomp[bc])} nodes, {len(inset)} off memory "
                         f"cycles, {len(multi)} boards with several memories")
            for v in reversed(order):
                m = {}
                for c in self.children(v):
                    if c in inset:
                        for b, x in self.repeat_maps[c].items():
                            if x > m.get(b, 0):
                                m[b] = x
                b = board_of[v]
                if b in multi:
                    m[b] = m.get(b, 0) + 1
                self.repeat_maps[v] = m
                if b not in multi:
                    continue
                if m[b] >= 2:
                    self.own[v] |= F_SECOND
                    second += 1
                if m[b] >= 3:
                    self.own[v] |= F_THREEFOLD
                    third += 1
        self.log(f"nodes starting a second board occurrence: {second}; a third: {third}")

    def _propagate(self):
        """Reach flags, longest mating line L (White moves) and Wn (max White turns on a line)."""
        n = self.n
        reach = array("l", [0]) * n
        L = array("l", [-1]) * n        # -1 undefined (failure reachable)
        Wn = array("l", [-1]) * n       # -1 infinite (cycle)
        for c in self.comps:            # successors first
            if len(c) > 1 or self.own[c[0]] & F_CYCLE:
                f = 0
                for v in c:
                    f |= self.own[v]
                    for ch in self.children(v):
                        if ch >= 0 and self.comp[ch] != self.comp[v]:
                            f |= reach[ch]
                for v in c:
                    reach[v] = f
                continue
            v = c[0]
            f = self.own[v]
            white = self.side[v] == 0
            best_l, best_w, undefined, infinite = 0, 0, False, False
            for ch in self.children(v):
                if ch >= 0:
                    f |= reach[ch]
                    if Wn[ch] < 0:
                        infinite = True
                    elif Wn[ch] > best_w:
                        best_w = Wn[ch]
                    if L[ch] < 0:
                        undefined = True
                    elif L[ch] > best_l:
                        best_l = L[ch]
                elif ch != MATE:
                    undefined = True
            reach[v] = f
            Wn[v] = -1 if infinite else best_w + (1 if white else 0)
            if white and Wn[v] >= 0 and Wn[v] > FIFTY_WHITE_MOVES:
                reach[v] |= F_FIFTY
            if not undefined and not (reach[v] & FAILURE_MASK) and self.cnt[v] > 0:
                L[v] = best_l + (1 if white else 0)
        self.reach, self.L, self.Wn = reach, L, Wn

    # ------------------------------------------------------------ results
    def start_results(self):
        out = []
        for s in self.starts:
            f = self.reach[s]
            if self.Wn[s] < 0:
                f |= F_CYCLE
            elif self.Wn[s] > FIFTY_WHITE_MOVES:
                f |= F_FIFTY
            out.append((s, f, self.L[s], self.Wn[s]))
        return out

    def line_to(self, v):
        """Shortest line (BFS discovery) from some start to node v: list of (node, edge_index)."""
        path = []
        while v != -1:
            path.append((v, self.parent_edge[v]))
            v = self.parent[v]
        path.reverse()
        return path   # path[0] is a start; each entry's edge is the edge INTO that node

    def longest_mating_line(self, s):
        """Follow children realising L (successful nodes only). Returns list of edge indices."""
        v, edges = s, []
        while True:
            o, k = self.off[v], self.cnt[v]
            best = None
            white = self.side[v] == 0
            for j in range(k):
                ch = self.child[o + j]
                if ch == MATE:
                    val = 1
                elif ch >= 0:
                    val = self.L[ch] + (1 if white else 0)
                else:
                    val = -9
                if best is None or val > best[0]:
                    best = (val, o + j, ch)
            edges.append(best[1])
            if best[2] < 0:
                return edges
            v = best[2]

    def threefold_witness(self, v):
        """From a node starting 3 occurrences of its board, follow the path realising them."""
        b = self.board_of[v]
        edges, cur, seen = [], v, 1
        while seen < 3:
            o, k = self.off[cur], self.cnt[cur]
            best = None
            for j in range(k):
                ch = self.child[o + j]
                if ch >= 0 and ch in self.repeat_maps:
                    x = self.repeat_maps[ch].get(b, 0)
                    if best is None or x > best[0]:
                        best = (x, o + j, ch)
            edges.append(best[1])
            cur = best[2]
            if self.board_of[cur] == b:
                seen += 1
        return edges

    def cycle_witness(self, v):
        """A closed walk v -> ... -> v inside v's SCC (edge indices)."""
        target, cv = v, self.comp[v]
        prev = {v: None}
        q = deque([v])
        while q:
            u = q.popleft()
            o, k = self.off[u], self.cnt[u]
            for j in range(k):
                ch = self.child[o + j]
                if ch < 0 or self.comp[ch] != cv:
                    continue
                if ch == target:
                    edges = [o + j]
                    while prev[u] is not None:
                        pu, pe = prev[u]
                        edges.append(pe)
                        u = pu
                    return list(reversed(edges))
                if ch not in prev:
                    prev[ch] = (u, o + j)
                    q.append(ch)
        return None

    def edge_source(self, eidx):
        return self.esrc[eidx]


def flag_names(f):
    return [name for bit, name in FLAG_NAMES.items() if f & bit]
