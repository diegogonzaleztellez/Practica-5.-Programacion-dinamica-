"""Problema del cambio (mínimo número de monedas) en tres versiones.

Dado un conjunto de denominaciones `coins` (cantidad ilimitada de cada una) y
un monto `amount`, se busca el menor número de monedas que suma exactamente
`amount`. Si no es posible se devuelve -1.

Recurrencia:
    C(0) = 0
    C(x) = 1 + min( C(x - c) )  para toda moneda c <= x
    C(x) = infinito si ninguna moneda cabe

Complejidad (k = número de denominaciones, A = monto):
    ingenua : O(k^A) en el peor caso
    memo    : O(k*A) tiempo, O(A) memoria
    tabular : O(k*A) tiempo, O(A) memoria
"""

INF = float("inf")


def coin_change_naive(coins, amount):
    """Recursividad ingenua."""
    def rec(x):
        if x == 0:
            return 0
        mejor = INF
        for c in coins:
            if c <= x:
                mejor = min(mejor, 1 + rec(x - c))
        return mejor

    r = rec(amount)
    return -1 if r == INF else r


def coin_change_memo(coins, amount):
    """Memoización (top-down)."""
    memo = {0: 0}

    def rec(x):
        if x in memo:
            return memo[x]
        mejor = INF
        for c in coins:
            if c <= x:
                mejor = min(mejor, 1 + rec(x - c))
        memo[x] = mejor
        return mejor

    r = rec(amount)
    return -1 if r == INF else r


def coin_change_tab(coins, amount):
    """Tabulación (bottom-up)."""
    dp = [INF] * (amount + 1)
    dp[0] = 0
    for x in range(1, amount + 1):
        for c in coins:
            if c <= x and dp[x - c] + 1 < dp[x]:
                dp[x] = dp[x - c] + 1
    return -1 if dp[amount] == INF else dp[amount]


def coin_change_tab_coins(coins, amount):
    """Tabulación con reconstrucción: devuelve (num_monedas, lista de monedas)."""
    dp = [INF] * (amount + 1)
    prev = [-1] * (amount + 1)
    dp[0] = 0
    for x in range(1, amount + 1):
        for c in coins:
            if c <= x and dp[x - c] + 1 < dp[x]:
                dp[x] = dp[x - c] + 1
                prev[x] = c
    if dp[amount] == INF:
        return -1, []
    usadas, x = [], amount
    while x > 0:
        usadas.append(prev[x])
        x -= prev[x]
    return dp[amount], sorted(usadas, reverse=True)


def coin_change_greedy(coins, amount):
    """Estrategia voraz (NO siempre óptima; solo para comparar)."""
    total, x = 0, amount
    for c in sorted(coins, reverse=True):
        total += x // c
        x %= c
    return total if x == 0 else -1
