from sys import stdin

n, m = map(int, stdin.readline().split())

edges = []
for _ in range(m):
  u, v = map(int, stdin.readline().split())
  edges.append((u, v))

perm = list(map(int, stdin.readline().split()))

pos = [0] * (n + 1)
for i in range(n):
  pos[perm[i]] = i

ans = "YES"
for u, v in edges:
  if pos[u] > pos[v]:
    ans = "NO"
    break

print(ans)
