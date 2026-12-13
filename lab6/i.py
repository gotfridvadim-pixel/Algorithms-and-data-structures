from collections import deque
from sys import stdin


def bfs(start, finish):
  queue = deque([start])
  dist[start[0]][start[1]] = 0

  moves = [
      (-2, -1),
      (-2, 1),
      (-1, -2),
      (-1, 2),
      (1, -2),
      (1, 2),
      (2, -1),
      (2, 1),
  ]

  while queue:
    x, y = queue.popleft()
    if (x, y) == finish:
      break

    for dx, dy in moves:
      nx, ny = x + dx, y + dy
      if 1 <= nx <= n and 1 <= ny <= n and dist[nx][ny] == -1:
        dist[nx][ny] = dist[x][y] + 1
        parent[nx][ny] = (x, y)
        queue.append((nx, ny))

  print(dist[finish[0]][finish[1]])

  path = []
  curr = finish
  while curr != -1:
    path.append(curr)
    curr = parent[curr[0]][curr[1]]

  for x, y in path[::-1]:
    print(x, y)


data = list(map(int, stdin.read().split()))
n = data[0]
start = (data[1], data[2])
finish = (data[3], data[4])

dist = [[-1] * (n + 1) for _ in range(n + 1)]
parent = [[-1] * (n + 1) for _ in range(n + 1)]

bfs(start, finish)
