import os
import gc
from _heapq import heappush, heappop
from _collections import deque

gc.disable()

INF = 1 << 62

try:
    import _json

    class _Ctx:
        pass

    def _bad_const(s):
        raise ValueError(s)

    _ctx = _Ctx()
    _ctx.object_hook = None
    _ctx.object_pairs_hook = None
    _ctx.parse_float = float
    _ctx.parse_int = int
    _ctx.parse_constant = _bad_const
    _ctx.strict = True
    _ctx.memo = {}
    _scanner = _json.make_scanner(_ctx)
except Exception:
    _scanner = None


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    name = None
    for fn in os.listdir(in_dir):
        if fn.endswith(".in"):
            name = fn
            break
    with open(os.path.join(in_dir, name), "rb") as f:
        data = f.read()
    nums = None
    if _scanner is not None:
        try:
            s = data.decode()
            s = "[" + s.replace("\n", ",").replace(" ", ",").rstrip(",") + "]"
            _ctx.memo = {}
            nums, endpos = _scanner(s, 0)
            if endpos != len(s):
                nums = None
        except Exception:
            nums = None
    if nums is None:
        nums = list(map(int, data.split()))
    push = heappush
    pop = heappop
    out_lines = []
    append_line = out_lines.append
    t = nums[0]
    i = 1
    for _ in range(t):
        n = nums[i]
        m = nums[i + 1]
        s = nums[i + 2]
        i += 3
        hubs = nums[i:i + s]
        i += s
        end = i + 3 * m
        dist = [INF] * n
        if m:
            ws = nums[i + 2:end:3]
            maxw = max(ws)
            minw = min(ws)
        else:
            maxw = 0
            minw = 0
        if maxw <= 128:
            # Dial's algorithm: circular buckets, heap jumps to next bucket
            adj = [[] for _ in range(n)]
            for j in range(i, end, 3):
                adj[nums[j]].append((nums[j + 1] << 20) | nums[j + 2])
            nb = 1
            while nb <= maxw:
                nb <<= 1
            mask = nb - 1
            buckets = [[] for _ in range(nb)]
            heap = []
            b0 = buckets[0]
            for h in hubs:
                dist[h] = 0
                b0.append(h)
            push(heap, 0)
            settled = 0
            while heap:
                cur = pop(heap)
                b = buckets[cur & mask]
                while b:
                    u = b.pop()
                    if dist[u] != cur:
                        continue
                    settled += 1
                    if settled == n:
                        heap = []
                        break
                    for e2 in adj[u]:
                        nd = cur + (e2 & 1048575)
                        v = e2 >> 20
                        if nd < dist[v]:
                            dist[v] = nd
                            bb = buckets[nd & mask]
                            if not bb:
                                push(heap, nd)
                            bb.append(v)
        elif m <= 4 * n:
            # sparse map: edges packed (w << 13) | v, sorted by weight
            adj = [[] for _ in range(n)]
            for j in range(i, end, 3):
                adj[nums[j]].append((nums[j + 2] << 13) | nums[j + 1])
            for lst in adj:
                lst.sort()
            if minw > 0 and maxw <= 2 * minw:
                # narrow weight band: SLF label-correcting, heap fallback
                inq = bytearray(n)
                dq = deque()
                for h in hubs:
                    dist[h] = 0
                    dq.append(h)
                    inq[h] = 1
                pops = 0
                cap = 2 * n
                ok = True
                while dq:
                    u = dq.popleft()
                    inq[u] = 0
                    pops += 1
                    if pops > cap:
                        ok = False
                        break
                    d = dist[u]
                    for e2 in adj[u]:
                        nd = d + (e2 >> 13)
                        v = e2 & 8191
                        if nd < dist[v]:
                            dist[v] = nd
                            if not inq[v]:
                                if dq and nd < dist[dq[0]]:
                                    dq.appendleft(v)
                                else:
                                    dq.append(v)
                                inq[v] = 1
                if ok:
                    i = end
                    unreach = dist.count(INF)
                    append_line(str(n - unreach) + " " + str(sum(dist) - INF * unreach))
                    continue
                dist = [INF] * n
            heap = []
            for h in hubs:
                dist[h] = 0
                push(heap, h)
            settled = 0
            while heap:
                e = pop(heap)
                u = e & 8191
                d = e >> 13
                if d != dist[u]:
                    continue
                settled += 1
                if settled == n:
                    break
                for e2 in adj[u]:
                    nd = d + (e2 >> 13)
                    v = e2 & 8191
                    if nd < dist[v]:
                        dist[v] = nd
                        push(heap, (nd << 13) | v)
        else:
            # dense map: edges packed (v << 20) | w, binary heap
            adj = [[] for _ in range(n)]
            for j in range(i, end, 3):
                adj[nums[j]].append((nums[j + 1] << 20) | nums[j + 2])
            heap = []
            for h in hubs:
                dist[h] = 0
                push(heap, h)
            settled = 0
            while heap:
                e = pop(heap)
                u = e & 8191
                d = e >> 13
                if d != dist[u]:
                    continue
                settled += 1
                if settled == n:
                    break
                for e2 in adj[u]:
                    nd = d + (e2 & 1048575)
                    v = e2 >> 20
                    if nd < dist[v]:
                        dist[v] = nd
                        push(heap, (nd << 13) | v)
        i = end
        unreach = dist.count(INF)
        append_line(str(n - unreach) + " " + str(sum(dist) - INF * unreach))
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, name[:-3] + ".out"), "w") as f:
        f.write("\n".join(out_lines) + "\n")


main()
