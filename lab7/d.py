import heapq


def dijkstra(graph, price):
    n = len(graph)
    dist = [float("inf")] * n
    dist[0] = 0

    pq = [(0, 0)] 

    while pq:
        cost, city = heapq.heappop(pq)

        if cost > dist[city]:
            continue

        if city == n - 1:
            return cost

        next_cost = cost + price[city]

        for neighbor in graph[city]:  
            if next_cost < dist[neighbor]:
                dist[neighbor] = next_cost
                heapq.heappush(pq, (next_cost, neighbor))

    return -1


n = int(input())
price = list(map(int, input().split()))
m = int(input())

graph = [[] for _ in range(n)]

for _ in range(m):
    a, b = map(int, input().split())
    a -= 1
    b -= 1

    graph[a].append(b)
    graph[b].append(a)

print(dijkstra(graph, price))