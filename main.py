import heapq
import os
import sys


# Multi-source Dijkstra from every hub at distance zero; the
# nearest-hub distance is what the brief asks to sum. Edges
# live in flat arrays, heap entries packed into single ints
# (dist << 13 | node) to cut tuple allocation. Small integer
# weights make Dial buckets viable; heap stays for safety.
def solve_map(data, pos):
    n = data[pos]
    m = data[pos + 1]
    s = data[pos + 2]
    pos += 3
    dist = [-1] * n
    heap = []
    for _ in range(s):
        hub = data[pos]
        pos += 1
        if dist[hub] != 0:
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
    heapq.heapify(heap)
    push = heapq.heappush
    pop = heapq.heappop
    while heap:
        packed = pop(heap)
        u = packed & 8191
        d = packed >> 13
        if d != dist[u]:
            continue
        i = head[u]
        while i >= 0:
            v = to[i]
            nd = d + weight[i]
            dv = dist[v]
            if dv < 0 or nd < dv:
                dist[v] = nd
                push(heap, (nd << 13) | v)
            i = nxt[i]
    count = 0
    total = 0
    for d in dist:
        if d >= 0:
            count += 1
            total += d
    return pos, f"{count} {total}"


def solve_bytes(raw):
    # C json scanner parse: 14.7ms vs 39.7ms split+map on p1.
    import json as _j
    data = _j.loads(b"[" + raw.replace(b"\n", b",").replace(b" ", b",").rstrip(b",") + b"]")
    if not data:
        return ""
    t = data[0]
    pos = 1
    out = []
    for _ in range(t):
        pos, line = solve_map(data, pos)
        out.append(line)
    return "\n".join(out) + "\n"


def main():
    indir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        names = sorted(n for n in os.listdir(indir) if n.endswith(".in"))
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
