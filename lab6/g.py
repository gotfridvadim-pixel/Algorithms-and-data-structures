from sys import setrecursionlimit, stdin

setrecursionlimit(200000)

n, m = map(int, stdin.readline().split())


if m != n - 1:
    print('NO')
    exit()

graph = [[] for _ in range(n + 1)]
for _ in range(m):
    u, v = map(int, stdin.readline().split())
    graph[u].append(v)
    graph[v].append(u)

visited = [False] * (n + 1)

def dfs(v):
    visited[v] = True
    for nxt in graph[v]:
        if not visited[nxt]:
            dfs(nxt)


dfs(1) 


if all(visited[1:]):# связность
    print('YES')
else:
    print('NO')
