
n = int(input())

graph = [list(map(int, input().split())) for _ in range(n)]

flag = True
for i in range(n):
    node = graph[i]
    for j in range(len(node)):
        if node[j] != graph[j][i]:
            flag = False

        if i == j and node[j] !=0:
            flag = False

print('YES' if flag else 'NO')
