def dfs(u, color):
    global possible
    table[u] = color
    for v in graph[u]:
        if table[v] == 0:
            #сажаем врага за противоположный стол
            dfs(v, 3 - color)
        elif table[v] == color:
            # два врага оказались за одним столом
            possible = False

n, m = map(int, input().split())

# список врагов для каждого гостя
graph = [[] for _ in range(n + 1)]
for _ in range(m):
    u, v = map(int, input().split())
    graph[u].append(v)
    graph[v].append(u)

# 0 — ещё не посажен, 1 — первый стол, 2 — второй стол
table = [0] * (n + 1)
possible = True

for i in range(1, n + 1):
    if table[i] == 0:
        dfs(i, 1)

if not possible:
    print("NO")
else:
    print("YES")
    first_table = [i for i in range(1, n + 1) if table[i] == 1]
    print(*first_table)
