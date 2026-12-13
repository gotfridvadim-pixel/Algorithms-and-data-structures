n = int(input())
dist = [list(map(int, input().split())) for _ in range(n)]


for k in range(n):
    for i in range(n):
        for j in range(n):
            dist[i][j] = min(dist[i][j], dist[i][k] + dist[k][j])


for i in range(n):
    if dist[i][i] < 0:
        print(-1)
        exit()


ans = float('inf')
for i in range(n):
    for j in range(n):
        if i != j and dist[i][j] < ans:
            ans = dist[i][j]

print(ans)

