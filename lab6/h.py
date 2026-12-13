from sys import stdin
from collections import deque

def bfs(start, finish):
    queue = deque([start])
    dist[start] = 0

    while queue:
        u = queue.popleft()
        if u == finish:
            break

        for v in graph[u]:
            if dist[v] == -1:
                dist[v] = dist[u] + 1
                parent[v] = u
                queue.append(v)


    if dist[finish] == -1:
        print(-1)
        return

    print(dist[finish])
    if dist[finish] > 0:
        path = []
        curr = finish
        while curr != -1:
            path.append(curr)
            curr = parent[curr]
        print(*path[::-1])


n = int(stdin.readline())
graph = {i + 1: [] for i in range(n)}

for i in range(n):
    s = list(map(int, stdin.readline().split()))
    for j in range(n):
        if s[j] != 0:
            graph[i + 1].append(j + 1)

start, finish = map(int, stdin.readline().split())
dist = [-1] * (n + 1)
parent = [-1] * (n + 1)

bfs(start, finish)
