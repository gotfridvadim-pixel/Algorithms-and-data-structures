from sys import stdin


def bfs(start):
    queue = [start]
    visited[start[0]][start[1]] = 0

    while queue:
        r, c = queue.pop(0)

        for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nr, nc = r + dr, c + dc
            
            if 0 <= nr < n and 0 <= nc < m: # границы
                if grid[nr][nc] == 0 and visited[nr][nc] == -1: #можно ли и посещали ли?
                    visited[nr][nc] = visited[r][c] + 1
                    queue.append((nr, nc))


n, m = map(int, stdin.readline().split())
grid = [list(map(int, stdin.readline().split())) for _ in range(n)]

visited = [[-1] * m for _ in range(n)]
bfs((0, 0))

print(visited[n - 1][m - 1])
