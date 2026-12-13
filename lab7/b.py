import heapq

NUM = int(input())

for _ in range(NUM):
    N, M = map(int, input().split())
    adj = [{} for _ in range(N)]
    
    for _ in range(M):
        v1, v2, length = map(int, input().split())
        adj[v1][v2] = length
        adj[v2][v1] = length
        
    start = int(input())
    
    INF = 2009000999
    distances = [INF] * N
    distances[start] = 0
    
    pq = [(0, start)]
    visited = [False] * N
    
    while pq:
        curr_dist, curr_v = heapq.heappop(pq)
        
        if visited[curr_v]:
            continue
        visited[curr_v] = True
        
        for neighbor, edge_len in adj[curr_v].items():
            new_dist = curr_dist + edge_len
            if new_dist < distances[neighbor]:
                distances[neighbor] = new_dist
                heapq.heappush(pq, (new_dist, neighbor))
                
    print(*distances)
