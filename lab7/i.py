n, m = map(int, input().split())

INF = float('inf')
dist = [[INF] * n for _ in range(n)]

for i in range(n):
    dist[i][i] = 0

for _ in range(m):
    s, e, l = map(int, input().split())
    s -= 1
    e -= 1
    dist[s][e] = min(dist[s][e], l)
    dist[e][s] = min(dist[e][s], l)

for k in range(n):
    for i in range(n):
        for j in range(n):
            if dist[i][k] + dist[k][j] < dist[i][j]:
                dist[i][j] = dist[i][k] + dist[k][j]

best_building = 0
min_max_dist = INF

for i in range(n):

    farthest = max(dist[i])
    
    if farthest < min_max_dist:
        min_max_dist = farthest
        best_building = i
        
print(best_building + 1)
