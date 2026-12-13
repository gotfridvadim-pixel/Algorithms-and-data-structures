import heapq

N = int(input())
d, v = map(int, input().split())
R = int(input())

g = [[] for _ in range(N + 1)]
for _ in range(R):
    u, t1, to, t2 = map(int, input().split())
    g[u].append((t1, to, t2))

INF = float('inf')
t = [INF] * (N + 1)
t[d] = 0

q = [(0, d)]
used = [False] * (N + 1)

while q:
    cur_t, cur_v = heapq.heappop(q)
    
    if used[cur_v]:
        continue
    used[cur_v] = True
    
    for t1, to, t2 in g[cur_v]:
        if cur_t <= t1 and t2 < t[to]:
            t[to] = t2
            heapq.heappush(q, (t2, to))

print(t[v] if t[v] != INF else -1)
