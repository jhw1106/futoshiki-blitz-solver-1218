import os
import sys

_cache = {}


def tables(n):
    t = _cache.get(n)
    if t is None:
        peers = []
        for r in range(n):
            for c in range(n):
                peers.append(
                    tuple(
                        [r * n + cc for cc in range(n) if cc != c]
                        + [rr * n + c for rr in range(n) if rr != r]
                    )
                )
        units = [tuple(r * n + c for c in range(n)) for r in range(n)]
        units += [tuple(r * n + c for r in range(n)) for c in range(n)]
        full = (1 << n) - 1
        # below[v]: values < v ; above[v]: values > v  (bit i = value i+1)
        below = [0] + [(1 << (v - 1)) - 1 for v in range(1, n + 2)]
        above = [full] + [full ^ ((1 << v) - 1) for v in range(1, n + 2)]
        t = (peers, units, full, below, above)
        _cache[n] = t
    return t


def propagate(dom, less, greater, peers, units, full, below, above, seed=None):
    ncells = len(dom)
    # After a guess only that cell changed, so seed the queue with it
    # instead of rechecking every cell; the first call seeds all cells.
    stack = list(range(ncells)) if seed is None else [seed]
    inqueue = bytearray(ncells)
    for cell in stack:
        inqueue[cell] = 1
    while True:
        while stack:
            cell = stack.pop()
            inqueue[cell] = 0
            d = dom[cell]
            if d == 0:
                return False
            if d & (d - 1) == 0:
                for p in peers[cell]:
                    if dom[p] & d:
                        nd = dom[p] & ~d
                        if nd == 0:
                            return False
                        dom[p] = nd
                        if not inqueue[p]:
                            inqueue[p] = 1
                            stack.append(p)
            if greater[cell]:
                keep = above[(d & -d).bit_length()]
                for b in greater[cell]:
                    nd = dom[b] & keep
                    if nd != dom[b]:
                        if nd == 0:
                            return False
                        dom[b] = nd
                        if not inqueue[b]:
                            inqueue[b] = 1
                            stack.append(b)
            if less[cell]:
                keep = below[d.bit_length()]
                for a in less[cell]:
                    nd = dom[a] & keep
                    if nd != dom[a]:
                        if nd == 0:
                            return False
                        dom[a] = nd
                        if not inqueue[a]:
                            inqueue[a] = 1
                            stack.append(a)
        # Hidden singles: a value that fits in one cell of a row/column.
        changed = False
        for unit in units:
            once = 0
            twice = 0
            for cell in unit:
                d = dom[cell]
                twice |= once & d
                once |= d
            if once != full:
                return False
            singles = once & ~twice
            if singles:
                for cell in unit:
                    inter = dom[cell] & singles
                    if inter and dom[cell] != inter:
                        if inter & (inter - 1):
                            return False
                        dom[cell] = inter
                        changed = True
                        if not inqueue[cell]:
                            inqueue[cell] = 1
                            stack.append(cell)
        if not changed:
            return True


def search(dom, less, greater, peers, units, full, below, above, seed=None):
    if not propagate(dom, less, greater, peers, units, full, below, above, seed):
        return None
    best = -1
    best_count = 99
    for i, d in enumerate(dom):
        cnt = d.bit_count()
        if 1 < cnt < best_count:
            best_count = cnt
            best = i
            if cnt == 2:
                break
    if best < 0:
        return dom
    d = dom[best]
    while d:
        bit = d & -d
        d ^= bit
        child = dom[:]
        child[best] = bit
        solved = search(child, less, greater, peers, units, full, below, above, best)
        if solved is not None:
            return solved
    return None


def solve_all(data):
    nums = list(map(int, data.split()))
    if not nums:
        return b""
    pos = 1
    out = []
    for _ in range(nums[0]):
        n = nums[pos]
        k = nums[pos + 1]
        pos += 2
        peers, units, full, below, above = tables(n)
        dom = []
        for _ in range(n * n):
            v = nums[pos]
            pos += 1
            dom.append(1 << (v - 1) if v else full)
        less = [[] for _ in range(n * n)]
        greater = [[] for _ in range(n * n)]
        for _ in range(k):
            a = nums[pos] * n + nums[pos + 1]
            b = nums[pos + 2] * n + nums[pos + 3]
            pos += 4
            greater[a].append(b)
            less[b].append(a)
        solved = search(dom, less, greater, peers, units, full, below, above)
        vals = [str(d.bit_length()) for d in solved]
        for r in range(n):
            out.append(" ".join(vals[r * n:(r + 1) * n]))
    return ("\n".join(out) + "\n").encode()


def main():
    infile = None
    try:
        for name in os.listdir("/input"):
            if name.endswith(".in"):
                infile = name
                break
    except OSError:
        pass
    if infile is None:
        sys.stdout.buffer.write(solve_all(sys.stdin.buffer.read()))
        return
    with open("/input/" + infile, "rb") as f:
        result = solve_all(f.read())
    os.makedirs("/output", exist_ok=True)
    with open("/output/" + infile[:-3] + ".out", "wb") as f:
        f.write(result)


if __name__ == "__main__":
    main()
