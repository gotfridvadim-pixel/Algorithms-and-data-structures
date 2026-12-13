import heapq

def dijkstra(graph, start, end):
    n = len(graph)
    dist = [float('inf')] * n
    dist[start] = 0
    
    pq = [(0, start)]
    
    while pq:
        current_dist, u = heapq.heappop(pq)

        if u == end:
            return current_dist
            
        if current_dist > dist[u]:
            continue

        for v in range(n):
            weight = graph[u][v]
            if weight >= 0:
                new_dist = current_dist + weight
                if new_dist < dist[v]:
                    dist[v] = new_dist
                    heapq.heappush(pq, (new_dist, v))
                    
    return -1



n, s, f = map(int, input().split())

s -= 1
f -= 1
graph = []

for _ in range(n):
    graph.append(list(map(int, input().split())))

print(dijkstra(graph, s, f))
