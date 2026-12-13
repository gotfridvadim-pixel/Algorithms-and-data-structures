from sys import setrecursionlimit, stdin

setrecursionlimit(200000)

def dfs(start):
    color[start] = 'gray'
    global cycle
    for v in graph[start]:
        if color[v] =='white':
            dfs(v)
        if color[v] == 'gray':
            cycle = True
    color[start] = 'black'

n = int(stdin.readline())

graph = {i + 1 : set() for i in range(n)}

for i in range(n):
    s = list(map(int, stdin.readline().split()))
    for j in range(n):
        if s[j] != 0:
            graph[i + 1].add(j + 1)


color = ['white']*(n + 1)
cycle = False

for i in range(1, n + 1):
    if color[i] == 'white':
        dfs(i)
        if cycle:
            print(1)
            break
else:
    print('0')