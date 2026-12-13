def dfs(u, color):
    global possible
    group[u] = color
    for v in graph[u]:
        if group[v] == 0:
            # Отправляем соседа по записке в противоположную группу
            dfs(v, 3 - color)
        elif group[v] == color:
            # два студента из одной группы обменивались записками
            possible = False

            
n, m = map(int, input().split())

# граф обменов записками
graph = [[] for _ in range(n + 1)]
for _ in range(m):
    u, v = map(int, input().split())
    graph[u].append(v)
    graph[v].append(u)

# 0 — не распределён, 1 — первая группа, 2 — вторая группа
group = [0] * (n + 1)
possible = True

# проверка всех компоненты связности графа
for i in range(1, n + 1):
    if group[i] == 0:
        dfs(i, 1)

print("YES" if possible else "NO")
