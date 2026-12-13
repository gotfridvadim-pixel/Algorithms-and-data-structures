import heapq

def dijkstra(graph, start, end):
    n = len(graph)
    dist = [float('inf')] * n
    dist[start] = 0
    prev = [-1] * n
    
    pq = [(0, start)]

    while pq:
        current_dist, u = heapq.heappop(pq)

        if u == end:

            path = []
            curr = end
            while curr != -1:
                path.append(curr + 1)
                curr = prev[curr]
            return path[::-1]
            
        if current_dist > dist[u]:
            continue
            
        for v in range(n):
            weight = graph[u][v]
            if weight >= 0:
                new_dist = current_dist + weight
                if new_dist < dist[v]:
                    dist[v] = new_dist
                    prev[v] = u
                    heapq.heappush(pq, (new_dist, v))
                    
    return [-1]


n, s, f = map(int, input().split())
s -= 1
f -= 1
g = []

for i in range(n):
    g.append(list(map(int, input().split())))

ans = dijkstra(g, s, f)
print(*ans)
