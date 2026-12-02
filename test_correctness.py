"""Pruebas de optimalidad/corrección de las tres versiones de cada problema.

Se comparan contra:
  1) casos con respuesta conocida (casos de libro y casos borde),
  2) fuerza bruta independiente sobre entradas aleatorias pequeñas,
  3) las tres versiones entre sí.

Ejecutar:  python3 test_correctness.py
"""
import itertools
import random
import sys
import threading
import unittest
from collections import deque

from knapsack import (knapsack_naive, knapsack_memo, knapsack_tab,
                      knapsack_tab_items, knapsack_greedy)
from coin_change import (coin_change_naive, coin_change_memo, coin_change_tab,
                         coin_change_tab_coins, coin_change_greedy)
from lcs import (lcsq_naive, lcsq_memo, lcsq_tab, lcsq_string,
                 lcs_naive, lcs_memo, lcs_tab, lcs_string)

KNAPSACK = [knapsack_naive, knapsack_memo, knapsack_tab]
COIN = [coin_change_naive, coin_change_memo, coin_change_tab]
LCSQ = [lcsq_naive, lcsq_memo, lcsq_tab]
LCS = [lcs_naive, lcs_memo, lcs_tab]


# ---------------------------- fuerza bruta -------------------------------
def brute_knapsack(w, v, W):
    mejor = 0
    for mask in range(1 << len(w)):
        pes = sum(w[i] for i in range(len(w)) if mask >> i & 1)
        if pes <= W:
            mejor = max(mejor, sum(v[i] for i in range(len(w)) if mask >> i & 1))
    return mejor


def brute_coin(coins, amount):
    """BFS sobre montos: independiente de la programación dinámica."""
    dist = {0: 0}
    cola = deque([0])
    while cola:
        x = cola.popleft()
        for c in coins:
            y = x + c
            if y <= amount and y not in dist:
                dist[y] = dist[x] + 1
                cola.append(y)
    return dist.get(amount, -1)


def es_subsecuencia(s, t):
    it = iter(t)
    return all(ch in it for ch in s)


def brute_lcsq(a, b):
    for k in range(len(a), -1, -1):
        for idx in itertools.combinations(range(len(a)), k):
            if es_subsecuencia("".join(a[i] for i in idx), b):
                return k
    return 0


def brute_lcs(a, b):
    mejor = 0
    for i in range(len(a)):
        for j in range(i + 1, len(a) + 1):
            if a[i:j] in b:
                mejor = max(mejor, j - i)
    return mejor


# ------------------------------- pruebas ---------------------------------
class TestMochila(unittest.TestCase):
    def test_libro(self):
        for f in KNAPSACK:
            self.assertEqual(f([10, 20, 30], [60, 100, 120], 50), 220, f.__name__)

    def test_bordes(self):
        for f in KNAPSACK:
            self.assertEqual(f([], [], 10), 0)           # sin objetos
            self.assertEqual(f([5], [10], 0), 0)         # capacidad 0
            self.assertEqual(f([5], [10], 4), 0)         # nada cabe
            self.assertEqual(f([5], [10], 5), 10)        # cabe justo
            self.assertEqual(f([1, 1, 1], [1, 1, 1], 100), 3)  # todo cabe

    def test_voraz_no_es_optimo(self):
        # La razón v/w engaña: el voraz toma el objeto 0 y pierde 220
        w, v, W = [10, 20, 30], [60, 100, 120], 50
        self.assertEqual(knapsack_greedy(w, v, W), 160)
        self.assertEqual(knapsack_tab(w, v, W), 220)

    def test_aleatorio_vs_fuerza_bruta(self):
        rnd = random.Random(1)
        for _ in range(150):
            n = rnd.randint(0, 10)
            w = [rnd.randint(1, 15) for _ in range(n)]
            v = [rnd.randint(1, 50) for _ in range(n)]
            W = rnd.randint(0, 40)
            esperado = brute_knapsack(w, v, W)
            for f in KNAPSACK:
                self.assertEqual(f(w, v, W), esperado, (f.__name__, w, v, W))

    def test_reconstruccion(self):
        rnd = random.Random(2)
        for _ in range(50):
            n = rnd.randint(1, 10)
            w = [rnd.randint(1, 15) for _ in range(n)]
            v = [rnd.randint(1, 50) for _ in range(n)]
            W = rnd.randint(1, 40)
            val, idx = knapsack_tab_items(w, v, W)
            self.assertEqual(val, knapsack_tab(w, v, W))
            self.assertEqual(sum(v[i] for i in idx), val)
            self.assertLessEqual(sum(w[i] for i in idx), W)


class TestCambio(unittest.TestCase):
    def test_conocidos(self):
        casos = [([1, 2, 5], 11, 3), ([2], 3, -1), ([1], 0, 0),
                 ([1, 3, 4], 6, 2), ([186, 419, 83, 408], 6249, 20),
                 ([5, 10], 3, -1), ([7], 49, 7)]
        for coins, amount, esperado in casos:
            if amount > 100 and coins != [7]:
                fs = [coin_change_memo, coin_change_tab]  # naive es inviable
            else:
                fs = COIN
            for f in fs:
                self.assertEqual(f(coins, amount), esperado, (f.__name__, coins, amount))

    def test_voraz_no_es_optimo(self):
        self.assertEqual(coin_change_greedy([1, 3, 4], 6), 3)   # 4+1+1
        self.assertEqual(coin_change_tab([1, 3, 4], 6), 2)      # 3+3

    def test_aleatorio_vs_bfs(self):
        rnd = random.Random(3)
        for _ in range(150):
            coins = rnd.sample(range(1, 12), rnd.randint(1, 4))
            amount = rnd.randint(0, 22)
            esperado = brute_coin(coins, amount)
            for f in COIN:
                self.assertEqual(f(coins, amount), esperado, (f.__name__, coins, amount))

    def test_reconstruccion(self):
        n, usadas = coin_change_tab_coins([1, 3, 4], 6)
        self.assertEqual((n, sum(usadas)), (2, 6))
        self.assertEqual(coin_change_tab_coins([2], 3), (-1, []))


class TestLCSq(unittest.TestCase):
    def test_conocidos(self):
        casos = [("ABCBDAB", "BDCABA", 4), ("AGGTAB", "GXTXAYB", 4),
                 ("", "ABC", 0), ("ABC", "", 0), ("ABC", "DEF", 0),
                 ("ABC", "ABC", 3), ("AAAA", "AA", 2)]
        for a, b, esperado in casos:
            for f in LCSQ:
                self.assertEqual(f(a, b), esperado, (f.__name__, a, b))

    def test_aleatorio_vs_fuerza_bruta(self):
        rnd = random.Random(4)
        for _ in range(120):
            a = "".join(rnd.choice("ABC") for _ in range(rnd.randint(0, 9)))
            b = "".join(rnd.choice("ABC") for _ in range(rnd.randint(0, 9)))
            esperado = brute_lcsq(a, b)
            for f in LCSQ:
                self.assertEqual(f(a, b), esperado, (f.__name__, a, b))

    def test_reconstruccion(self):
        rnd = random.Random(5)
        for _ in range(60):
            a = "".join(rnd.choice("ABCD") for _ in range(rnd.randint(0, 12)))
            b = "".join(rnd.choice("ABCD") for _ in range(rnd.randint(0, 12)))
            s = lcsq_string(a, b)
            self.assertEqual(len(s), lcsq_tab(a, b))
            self.assertTrue(es_subsecuencia(s, a) and es_subsecuencia(s, b))


class TestLCS(unittest.TestCase):
    def test_conocidos(self):
        casos = [("ABABC", "BABCA", 4), ("GeeksforGeeks", "GeeksQuiz", 5),
                 ("", "ABC", 0), ("ABC", "DEF", 0), ("ABC", "ABC", 3),
                 ("AAAA", "AA", 2), ("xyzABCw", "ABCxyz", 3)]
        for a, b, esperado in casos:
            for f in LCS:
                self.assertEqual(f(a, b), esperado, (f.__name__, a, b))

    def test_aleatorio_vs_fuerza_bruta(self):
        rnd = random.Random(6)
        for _ in range(120):
            a = "".join(rnd.choice("ABC") for _ in range(rnd.randint(0, 9)))
            b = "".join(rnd.choice("ABC") for _ in range(rnd.randint(0, 9)))
            esperado = brute_lcs(a, b)
            for f in LCS:
                self.assertEqual(f(a, b), esperado, (f.__name__, a, b))

    def test_subcadena_vs_subsecuencia(self):
        # La subsecuencia siempre es >= que la subcadena; aquí es estrictamente mayor
        a, b = "ABXCD", "ABYCD"
        self.assertEqual(lcs_tab(a, b), 2)
        self.assertEqual(lcsq_tab(a, b), 4)

    def test_reconstruccion(self):
        rnd = random.Random(7)
        for _ in range(60):
            a = "".join(rnd.choice("ABCD") for _ in range(rnd.randint(0, 12)))
            b = "".join(rnd.choice("ABCD") for _ in range(rnd.randint(0, 12)))
            s = lcs_string(a, b)
            self.assertEqual(len(s), lcs_tab(a, b))
            if s:
                self.assertIn(s, a)
                self.assertIn(s, b)


class TestEquivalenciaEnTamanosMedianos(unittest.TestCase):
    """Memo y tabulación deben coincidir también en entradas grandes."""

    def test_grandes(self):
        rnd = random.Random(8)
        n = 60
        w = [rnd.randint(1, 30) for _ in range(n)]
        v = [rnd.randint(1, 100) for _ in range(n)]
        self.assertEqual(knapsack_memo(w, v, 400), knapsack_tab(w, v, 400))
        self.assertEqual(coin_change_memo([1, 5, 10, 25], 3000),
                         coin_change_tab([1, 5, 10, 25], 3000))
        a = "".join(rnd.choice("ACGT") for _ in range(300))
        b = "".join(rnd.choice("ACGT") for _ in range(300))
        self.assertEqual(lcsq_memo(a, b), lcsq_tab(a, b))
        self.assertEqual(lcs_memo(a, b), lcs_tab(a, b))


def main():
    # La memoización recursiva necesita pila grande para entradas grandes
    sys.setrecursionlimit(1_000_000)
    threading.stack_size(256 * 1024 * 1024)
    resultado = {}

    def correr():
        suite = unittest.defaultTestLoader.loadTestsFromModule(sys.modules[__name__])
        resultado["r"] = unittest.TextTestRunner(verbosity=2).run(suite)

    t = threading.Thread(target=correr)
    t.start()
    t.join()
    sys.exit(0 if resultado["r"].wasSuccessful() else 1)


if __name__ == "__main__":
    main()
