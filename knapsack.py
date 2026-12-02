"""Problema de la mochila 0/1 en tres versiones.

Dado n objetos con pesos w[i] y valores v[i], y una capacidad W, se busca el
valor máximo que cabe en la mochila sin partir objetos.

Recurrencia (i = objetos considerados, cap = capacidad restante):
    K(0, cap) = 0                         K(i, 0) = 0
    K(i, cap) = K(i-1, cap)                                  si w[i] > cap
    K(i, cap) = max(K(i-1, cap), v[i] + K(i-1, cap - w[i]))  en otro caso

Complejidad:
    ingenua : O(2^n) tiempo, O(n) pila
    memo    : O(n*W) tiempo, O(n*W) memoria
    tabular : O(n*W) tiempo, O(n*W) memoria
"""


def knapsack_naive(w, v, W):
    """Recursividad ingenua: explora tomar / no tomar cada objeto."""
    def rec(i, cap):
        if i == 0 or cap == 0:
            return 0
        if w[i - 1] > cap:
            return rec(i - 1, cap)
        return max(rec(i - 1, cap),
                   v[i - 1] + rec(i - 1, cap - w[i - 1]))

    return rec(len(w), W)


def knapsack_memo(w, v, W):
    """Memoización (top-down): guarda K(i, cap) en un diccionario."""
    memo = {}

    def rec(i, cap):
        if i == 0 or cap == 0:
            return 0
        clave = (i, cap)
        if clave in memo:
            return memo[clave]
        if w[i - 1] > cap:
            res = rec(i - 1, cap)
        else:
            res = max(rec(i - 1, cap),
                      v[i - 1] + rec(i - 1, cap - w[i - 1]))
        memo[clave] = res
        return res

    return rec(len(w), W)


def knapsack_tab(w, v, W):
    """Tabulación (bottom-up): llena la tabla dp[i][cap]."""
    n = len(w)
    dp = [[0] * (W + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        wi, vi = w[i - 1], v[i - 1]
        fila_ant, fila = dp[i - 1], dp[i]
        for cap in range(1, W + 1):
            fila[cap] = fila_ant[cap]
            if wi <= cap:
                cand = vi + fila_ant[cap - wi]
                if cand > fila[cap]:
                    fila[cap] = cand
    return dp[n][W]


def knapsack_tab_items(w, v, W):
    """Tabulación con reconstrucción: devuelve (valor, índices elegidos)."""
    n = len(w)
    dp = [[0] * (W + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        for cap in range(W + 1):
            dp[i][cap] = dp[i - 1][cap]
            if w[i - 1] <= cap:
                dp[i][cap] = max(dp[i][cap],
                                 v[i - 1] + dp[i - 1][cap - w[i - 1]])
    elegidos, cap = [], W
    for i in range(n, 0, -1):
        if dp[i][cap] != dp[i - 1][cap]:
            elegidos.append(i - 1)
            cap -= w[i - 1]
    return dp[n][W], sorted(elegidos)


def knapsack_greedy(w, v, W):
    """Heurística voraz por razón valor/peso (NO es óptima; solo comparación)."""
    orden = sorted(range(len(w)), key=lambda i: v[i] / w[i], reverse=True)
    total, cap = 0, W
    for i in orden:
        if w[i] <= cap:
            total += v[i]
            cap -= w[i]
    return total
