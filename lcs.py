"""Subsecuencia común más larga (LCSq) y Subcadena común más larga (LCS).

* LCSq: los caracteres deben aparecer en el mismo orden, pero NO
  necesariamente contiguos.
* LCS (substring): los caracteres deben ser contiguos en ambas cadenas.

Cada problema se resuelve con recursividad ingenua, memoización y tabulación.

Complejidad (n = |a|, m = |b|):
                        ingenua        memo            tabular
    LCSq                O(2^(n+m))     O(n*m)          O(n*m)
    LCS (substring)     O(2^(n+m))     O(n*m*min(n,m)) O(n*m)
"""

# --------------------------------------------------------------------------
# LCSq: subsecuencia común más larga
#   L(i, j) = 0                              si i = 0 o j = 0
#   L(i, j) = 1 + L(i-1, j-1)                si a[i] == b[j]
#   L(i, j) = max(L(i-1, j), L(i, j-1))      en otro caso
# --------------------------------------------------------------------------


def lcsq_naive(a, b):
    def rec(i, j):
        if i == 0 or j == 0:
            return 0
        if a[i - 1] == b[j - 1]:
            return 1 + rec(i - 1, j - 1)
        return max(rec(i - 1, j), rec(i, j - 1))

    return rec(len(a), len(b))


def lcsq_memo(a, b):
    memo = {}

    def rec(i, j):
        if i == 0 or j == 0:
            return 0
        clave = (i, j)
        if clave in memo:
            return memo[clave]
        if a[i - 1] == b[j - 1]:
            res = 1 + rec(i - 1, j - 1)
        else:
            res = max(rec(i - 1, j), rec(i, j - 1))
        memo[clave] = res
        return res

    return rec(len(a), len(b))


def _tabla_lcsq(a, b):
    n, m = len(a), len(b)
    dp = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        ai = a[i - 1]
        fila_ant, fila = dp[i - 1], dp[i]
        for j in range(1, m + 1):
            if ai == b[j - 1]:
                fila[j] = fila_ant[j - 1] + 1
            else:
                fila[j] = fila_ant[j] if fila_ant[j] >= fila[j - 1] else fila[j - 1]
    return dp


def lcsq_tab(a, b):
    return _tabla_lcsq(a, b)[len(a)][len(b)]


def lcsq_string(a, b):
    """Reconstruye una subsecuencia común más larga (usa la tabla)."""
    dp = _tabla_lcsq(a, b)
    i, j, out = len(a), len(b), []
    while i > 0 and j > 0:
        if a[i - 1] == b[j - 1]:
            out.append(a[i - 1])
            i -= 1
            j -= 1
        elif dp[i - 1][j] >= dp[i][j - 1]:
            i -= 1
        else:
            j -= 1
    return "".join(reversed(out))


# --------------------------------------------------------------------------
# LCS: subcadena común más larga (contigua)
#   rec(i, j, c): c = longitud de la racha contigua acumulada.
#   Si a[i] == b[j] se puede extender la racha (c + 1); en cualquier caso se
#   puede "cortar" la racha avanzando en a o en b con c = 0.
# --------------------------------------------------------------------------


def lcs_naive(a, b):
    def rec(i, j, c):
        if i == 0 or j == 0:
            return c
        mejor = c
        if a[i - 1] == b[j - 1]:
            mejor = rec(i - 1, j - 1, c + 1)
        return max(mejor, rec(i - 1, j, 0), rec(i, j - 1, 0))

    return rec(len(a), len(b), 0)


def lcs_memo(a, b):
    memo = {}

    def rec(i, j, c):
        if i == 0 or j == 0:
            return c
        clave = (i, j, c)
        if clave in memo:
            return memo[clave]
        mejor = c
        if a[i - 1] == b[j - 1]:
            mejor = rec(i - 1, j - 1, c + 1)
        res = max(mejor, rec(i - 1, j, 0), rec(i, j - 1, 0))
        memo[clave] = res
        return res

    return rec(len(a), len(b), 0)


def lcs_tab(a, b):
    """dp[i][j] = longitud del sufijo común más largo de a[:i] y b[:j]."""
    n, m = len(a), len(b)
    previa = [0] * (m + 1)
    mejor = 0
    for i in range(1, n + 1):
        actual = [0] * (m + 1)
        ai = a[i - 1]
        for j in range(1, m + 1):
            if ai == b[j - 1]:
                actual[j] = previa[j - 1] + 1
                if actual[j] > mejor:
                    mejor = actual[j]
        previa = actual
    return mejor


def lcs_string(a, b):
    """Devuelve la subcadena común más larga (tabulación + reconstrucción)."""
    n, m = len(a), len(b)
    dp = [[0] * (m + 1) for _ in range(n + 1)]
    mejor, fin = 0, 0
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            if a[i - 1] == b[j - 1]:
                dp[i][j] = dp[i - 1][j - 1] + 1
                if dp[i][j] > mejor:
                    mejor, fin = dp[i][j], i
    return a[fin - mejor:fin]
