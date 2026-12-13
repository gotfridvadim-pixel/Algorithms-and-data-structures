import sys

sys.setrecursionlimit(20000)

def dfs(r, c):
   
    grid[r][c] = '.'
    
    for dr, dc in directions:
        nr, nc = r + dr, c + dc
        # Проверяем, что не вышли за границы листа и соседняя клетка целая
        if 0 <= nr < m and 0 <= nc < n and grid[nr][nc] == '#':
            dfs(nr, nc)

m, n = map(int, input().split())
grid = [list(input().strip()) for _ in range(m)]

# сдвиги: вверх, вниз, влево, вправо
directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]

pieces = 0
for i in range(m):
    for j in range(n):
        if grid[i][j] == '#':
            pieces += 1
            dfs(i, j)

print(pieces)
