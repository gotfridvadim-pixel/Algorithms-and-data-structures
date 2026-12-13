from sys import setrecursionlimit, stdin

setrecursionlimit(200000)

def dfs(start):
    visited[start] = True
    comp.append(start)
    for v in graph[start]:
        if not visited[v]:
            dfs(v)


n, m = map(int, stdin.readline().split())

graph = {i: set() for i in range(1, n + 1)}

for _ in range(m):
    u, v = map(int, stdin.readline().split())
    graph[u].add(v)
    graph[v].add(u)

visited = [False] * (n + 1)
components = []

for i in range(1, n + 1):
    if not visited[i]:
        comp = []
        dfs(i)
        components.append(comp)


print(len(components))
for comp in components:
    print(len(comp))
    print(*comp)
