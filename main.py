import sys
from bisect import bisect_right
from itertools import accumulate

def _pareto(states):
    # states: list of (w, v) sorted by (w, v); keep max v per w, then drop dominated.
    d = dict(states)
    items = list(d.items())
    vs = [v for _, v in items]
    rm = list(accumulate(vs, max))
    prev = [-1] + rm[:-1]
    return [(w, v) for (w, v), v2, p in zip(items, vs, prev) if v2 > p]

def _sparse_dp(items, W):
    states = [(0, 0)]
    for wi, vi in items:
        new = [(w + wi, v + vi) for w, v in states if w + wi <= W]
        if not new:
            continue
        states = _pareto(sorted(states + new))
        if len(states) > 3000:
            return None
    return states[-1][1] if states else 0

def _mitm(items, W):
    n = len(items)
    h = n // 2
    def enum(part):
        cur = [(0, 0)]
        for wi, vi in part:
            add = [(w + wi, v + vi) for w, v in cur if w + wi <= W]
            cur = _pareto(sorted(cur + add))
        return cur
    left = enum(items[:h])
    right = enum(items[h:])
    rw = [w for w, _ in right]
    rv = [v for _, v in right]
    best = 0
    for w, v in left:
        rem = W - w
        j = bisect_right(rw, rem) - 1
        if j >= 0:
            tot = v + rv[j]
            if tot > best:
                best = tot
    return best

def _cap_dp(items, W):
    dp = [0] * (W + 1)
    for wi, vi in items:
        dp[wi:] = [a if a >= b else b for a, b in
                   zip(dp[wi:], map(vi.__add__, dp))]
    return dp[W]

def _val_dp(items, W, V):
    INF = 10 ** 15
    dw = [INF] * (V + 1)
    dw[0] = 0
    for wi, vi in items:
        dw[vi:] = list(map(min, dw[vi:], map(wi.__add__, dw)))
    for v in range(V, -1, -1):
        if dw[v] <= W:
            return v
    return 0

def _bnb(items, W):
    # Branch and bound, items sorted by density desc; exact.
    # Fractional bound via prefix sums + bisect: O(log n) per node.
    free = sum(v for w, v in items if w == 0)
    items = [(w, v) for w, v in items if w > 0]
    if not items:
        return free
    items = sorted(items, key=lambda x: x[1] / x[0], reverse=True)
    n = len(items)
    pw = [0] * (n + 1)
    pv = [0] * (n + 1)
    for i, (wi, vi) in enumerate(items):
        pw[i + 1] = pw[i] + wi
        pv[i + 1] = pv[i] + vi
    # greedy incumbent
    w = v = 0
    for wi, vi in items:
        if w + wi <= W:
            w += wi
            v += vi
    best = v
    dens = [vi / wi for wi, vi in items]
    stack = [(0, 0, 0)]
    while stack:
        i, w, v = stack.pop()
        if i == n:
            if v > best:
                best = v
            continue
        if v + (pv[n] - pv[i]) <= best:
            continue
        rem = W - w
        # largest j >= i with pw[j]-pw[i] <= rem
        j = bisect_right(pw, pw[i] + rem, i, n + 1) - 1
        bound = v + (pv[j] - pv[i])
        if j < n:
            bound += (rem - (pw[j] - pw[i])) * dens[j]
        if bound <= best:
            continue
        wi, vi = items[i]
        stack.append((i + 1, w, v))          # skip branch (explored later)
        if w + wi <= W:
            stack.append((i + 1, w + wi, v + vi))  # take branch first
    return best + free

def knapsack(items, W):
    free = 0
    filt = []
    for w, v in items:
        if w > W or v <= 0:
            if w == 0 and v > 0:
                free += v
            continue
        if w == 0:
            free += v
        else:
            filt.append((w, v))
    if not filt or W <= 0:
        return free
    items = filt
    n = len(items)
    if n == 1:
        return free + items[0][1]
    total_v = 0
    for _, v in items:
        total_v += v
    if n <= 36:
        return free + _mitm(items, W)
    if n * W <= 3000000:
        return free + _cap_dp(items, W)
    if n * total_v <= 3000000:
        return free + _val_dp(items, W, total_v)
    # sparse Pareto DP: fastest when the nondominated frontier stays small
    r = _sparse_dp(items, W)
    if r is not None:
        return free + r
    return free + _bnb(items, W)

def main():
    data = list(map(int, sys.stdin.buffer.read().split()))
    if not data:
        return
    t = data[0]
    idx = 1
    out = []
    for _ in range(t):
        n = data[idx]; W = data[idx + 1]; idx += 2
        items = []
        for _ in range(n):
            items.append((data[idx], data[idx + 1])); idx += 2
        out.append(str(knapsack(items, W)))
    sys.stdout.write("\n".join(out))

if __name__ == "__main__":
    main()
