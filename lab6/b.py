n = int(input())

graph = [list(map(int, input().split())) for _ in range(n)]

source = []# исток
sink = [] # сток

len_one_graph = len(graph[0])
for i in range(n):
    node = graph[i]
    if node.count(0) == len_one_graph:
        sink.append(i + 1)

    flag = True

    for j in range(n):
        if graph[j][i] == 1: # смотрит строку-столбец
            flag = False
            break

    if flag:
        source.append(i + 1)


print( len(source), *source, len(sink), *sink, sep='\n')

    