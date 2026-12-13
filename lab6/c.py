n, m = map(int, input().split())

matrix = [[0] * n for _ in range(n)]

flag = True
for _ in range(m):
    a, b = map(int, input().split())

    matrix[a - 1][b - 1] = 1
    matrix[b - 1][a - 1] = 1


m_max = n*(n - 1) 

su = sum(sum(g) for g in matrix)
print('YES' if su==m_max else 'NO')

