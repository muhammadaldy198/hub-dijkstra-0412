import os
import sys
from _heapq import heappop, heappush, heapify
from _json import make_scanner


# Fastest-Python shortest paths, mechanism notes:
# - Parse: the C JSON scanner from _json directly, so no json
#   package compile cost on every run; the input layout is
#   fixed (ints separated by one space or LF), so swapping
#   both separators for commas makes one JSON array of ints.
# - Heap: _heapq C functions directly, no heapq.py compile.
# - Edges in flat arrays (head/to/weight/next linked lists),
#   heap entries packed as one int (dist << 13 | node; node
#   is under 8192 by the brief's 5000-node bound).
# - dist starts at a huge sentinel so relaxation is a single
#   comparison, and the reachable count/sum come from the
#   C loops in list.count and sum, correcting for sentinel
#   entries. Distances stay exact Python ints, so long-road
#   sums past 2^53 in intermediate form never round.
class _ScanContext:
    object_hook = None
    object_pairs_hook = None
    parse_float = float
    parse_int = int
    parse_constant = None
    strict = True
    memo = {}


_scan = make_scanner(_ScanContext())
_INF = 1 << 62


def solve_bytes(raw):
    if not raw.strip():
        return ""
    data = _scan(
        "[" + raw.replace(b"\n", b",").replace(b" ", b",").decode().rstrip(",") + "]",
        0,
    )[0]
    t = data[0]
    pos = 1
    out = []
    inf = _INF
    pop = heappop
    push = heappush
    for _ in range(t):
        n = data[pos]
        m = data[pos + 1]
        s = data[pos + 2]
        pos += 3
        dist = [inf] * n
        heap = []
        for _ in range(s):
            hub = data[pos]
            pos += 1
            if dist[hub]:
                dist[hub] = 0
                heap.append(hub)
        head = [-1] * n
        to = [0] * m
        weight = [0] * m
        nxt = [0] * m
        for i in range(m):
            u = data[pos]
            to[i] = data[pos + 1]
            weight[i] = data[pos + 2]
            pos += 3
            nxt[i] = head[u]
            head[u] = i
        heapify(heap)
        while heap:
            entry = pop(heap)
            u = entry & 8191
            d = entry >> 13
            if d != dist[u]:
                continue
            i = head[u]
            while i >= 0:
                v = to[i]
                nd = d + weight[i]
                if nd < dist[v]:
                    dist[v] = nd
                    push(heap, (nd << 13) | v)
                i = nxt[i]
        unreached = dist.count(inf)
        out.append(f"{n - unreached} {sum(dist) - unreached * inf}")
    return "\n".join(out) + "\n"


def main():
    indir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        names = sorted(name for name in os.listdir(indir) if name.endswith(".in"))
    except OSError:
        names = []
    if names:
        os.makedirs(outdir, exist_ok=True)
        for name in names:
            with open(os.path.join(indir, name), "rb") as fh:
                result = solve_bytes(fh.read())
            with open(os.path.join(outdir, name[:-3] + ".out"), "w") as fh:
                fh.write(result)
    else:
        sys.stdout.write(solve_bytes(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
