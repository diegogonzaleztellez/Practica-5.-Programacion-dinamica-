"""Benchmark de eficiencia: tiempo de las tres versiones según el tamaño.

Cada corrida se ejecuta en un proceso aparte con límite de tiempo (TIMEOUT);
si la recursividad ingenua lo excede se registra como None ("no terminó").
También verifica que las tres versiones devuelvan el mismo resultado
(optimalidad) en cada tamaño donde terminaron.

Ejecutar:  python3 benchmark.py     -> genera resultados.json
"""
import json
import multiprocessing as mp
import random
import sys
import threading
import time

from knapsack import knapsack_naive, knapsack_memo, knapsack_tab
from coin_change import coin_change_naive, coin_change_memo, coin_change_tab
from lcs import (lcsq_naive, lcsq_memo, lcsq_tab,
                 lcs_naive, lcs_memo, lcs_tab)

TIMEOUT = 20      # segundos por corrida
REPETICIONES = 3  # se toma el mejor tiempo de las corridas rápidas


def _hijo(fn, args, cola):
    sys.setrecursionlimit(1_000_000)
    threading.stack_size(512 * 1024 * 1024)

    def correr():
        mejor, res = None, None
        for _ in range(REPETICIONES):
            t0 = time.perf_counter()
            res = fn(*args)
            dt = time.perf_counter() - t0
            mejor = dt if mejor is None else min(mejor, dt)
            if dt > 2:  # corridas lentas: una sola repetición
                break
        cola.put((mejor, res))

    th = threading.Thread(target=correr)
    th.start()
    th.join()


def medir(fn, args):
    """Devuelve (segundos, resultado) o (None, None) si excede TIMEOUT."""
    ctx = mp.get_context("fork")
    cola = ctx.Queue()
    p = ctx.Process(target=_hijo, args=(fn, args, cola))
    p.start()
    try:
        t, r = cola.get(timeout=TIMEOUT)
    except Exception:
        p.terminate()
        p.join()
        return None, None
    p.join()
    return t, r


def cadena(rnd, n, alfabeto="ACGT"):
    return "".join(rnd.choice(alfabeto) for _ in range(n))


def experimento(nombre, tamanos, generar, fns):
    """fns = {'naive': f, 'memo': f, 'tab': f}; generar(n) -> tupla de args."""
    filas = []
    for n in tamanos:
        args = generar(n)
        fila = {"n": n}
        resultados = {}
        for etiqueta, f in fns.items():
            t, r = medir(f, args)
            fila[etiqueta] = t
            resultados[etiqueta] = r
            print(f"{nombre:10s} n={n:<6} {etiqueta:5s} "
                  f"{'TIMEOUT' if t is None else f'{t:.6f}s'}", flush=True)
        vistos = {r for r in resultados.values() if r is not None}
        fila["resultado"] = next(iter(vistos)) if vistos else None
        fila["coinciden"] = len(vistos) == 1
        filas.append(fila)
    return filas


def main():
    rnd = random.Random(2026)
    res = {}

    # ---------------- Mochila: n objetos, W = 25*n (mitad aprox. cabe) ----
    def gen_mochila(n):
        w = [rnd.randint(1, 50) for _ in range(n)]
        v = [rnd.randint(1, 100) for _ in range(n)]
        return (w, v, 25 * n)

    res["mochila_exp"] = experimento(
        "mochila", [10, 14, 18, 22, 24, 26], gen_mochila,
        {"naive": knapsack_naive, "memo": knapsack_memo, "tab": knapsack_tab})
    res["mochila_pd"] = experimento(
        "mochila", [25, 50, 100, 200, 300, 400], gen_mochila,
        {"memo": knapsack_memo, "tab": knapsack_tab})

    # ---------------- Cambio: monedas fijas, crece el monto --------------
    monedas = [1, 5, 10, 25]
    res["cambio_exp"] = experimento(
        "cambio", [10, 20, 30, 40, 50, 60], lambda n: (monedas, n),
        {"naive": coin_change_naive, "memo": coin_change_memo,
         "tab": coin_change_tab})
    res["cambio_pd"] = experimento(
        "cambio", [100, 1000, 5000, 10000, 20000, 50000], lambda n: (monedas, n),
        {"memo": coin_change_memo, "tab": coin_change_tab})

    # ---------------- LCSq y LCS: cadenas aleatorias de longitud n -------
    def gen_cadenas(n):
        return (cadena(rnd, n), cadena(rnd, n))

    res["lcsq_exp"] = experimento(
        "LCSq", [6, 8, 10, 11, 12, 13], gen_cadenas,
        {"naive": lcsq_naive, "memo": lcsq_memo, "tab": lcsq_tab})
    res["lcsq_pd"] = experimento(
        "LCSq", [50, 100, 200, 400, 800, 1200], gen_cadenas,
        {"memo": lcsq_memo, "tab": lcsq_tab})

    res["lcs_exp"] = experimento(
        "LCS", [6, 8, 10, 11, 12, 13], gen_cadenas,
        {"naive": lcs_naive, "memo": lcs_memo, "tab": lcs_tab})
    res["lcs_pd"] = experimento(
        "LCS", [50, 100, 200, 400, 800, 1200], gen_cadenas,
        {"memo": lcs_memo, "tab": lcs_tab})

    # ---------------- Peor caso de LCS (subcadena): cadenas iguales ------
    # En 'AAAA...' la racha crece al máximo: la memoización (i,j,c) se
    # vuelve cúbica mientras la tabulación sigue siendo O(n*m).
    res["lcs_peor"] = experimento(
        "LCS-peor", [25, 50, 100, 150, 200], lambda n: ("A" * n, "A" * n),
        {"memo": lcs_memo, "tab": lcs_tab})

    # ---------------- Peor caso de LCSq: alfabetos disjuntos -------------
    # Sin coincidencias la recursión ingenua hace ~C(2n, n) llamadas,
    # independiente de la suerte de las cadenas aleatorias.
    res["lcsq_peor"] = experimento(
        "LCSq-peor", [8, 10, 12, 13, 14], lambda n: ("A" * n, "B" * n),
        {"naive": lcsq_naive, "memo": lcsq_memo, "tab": lcsq_tab})

    with open("resultados.json", "w") as f:
        json.dump(res, f, indent=2)
    print("\nListo: resultados.json")


if __name__ == "__main__":
    main()
