"""Genera las gráficas del reporte a partir de resultados.json.

Paleta: primeros 3 slots categóricos (azul, naranja, aqua), validados para
todos los pares. Además de color se usan marcadores y estilos distintos.
"""
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

INK = "#191919"
INK2 = "#666666"
GRID = "#e7e7e7"
AXIS = "#c2c2c2"
ESTILO = {
    "naive": dict(color="#257de0", marker="o", label="Recursividad ingenua"),
    "memo": dict(color="#f47230", marker="s", label="Memoización"),
    "tab": dict(color="#00b894", marker="^", label="Tabulación"),
}

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 9,
    "axes.edgecolor": AXIS, "axes.labelcolor": INK2,
    "xtick.color": INK2, "ytick.color": INK2,
    "axes.titlecolor": INK, "axes.titlesize": 10, "axes.titleweight": "bold",
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.8,
    "axes.axisbelow": True, "figure.facecolor": "white",
})

R = json.load(open("resultados.json"))
os.makedirs("graficas", exist_ok=True)


def serie(filas, clave):
    xs = [f["n"] for f in filas if f.get(clave) is not None]
    ys = [f[clave] for f in filas if f.get(clave) is not None]
    return xs, ys


def panel(ax, filas, claves, titulo, xlabel, logx=False):
    for c in claves:
        xs, ys = serie(filas, c)
        e = ESTILO[c]
        ax.plot(xs, ys, color=e["color"], marker=e["marker"], markersize=6,
                linewidth=2, label=e["label"], markeredgecolor="white",
                markeredgewidth=0.8)
    ax.set_yscale("log")
    if logx:
        ax.set_xscale("log")
    ax.set_title(titulo, loc="left")
    ax.set_xlabel(xlabel)
    ax.set_ylabel("Tiempo (s, escala log)")


def figura(nombre, izq, der):
    """izq/der = (clave_resultados, series, titulo, xlabel, logx)."""
    fig, axs = plt.subplots(1, 2, figsize=(8.4, 3.3))
    for ax, (clave, series, titulo, xlabel, logx) in zip(axs, (izq, der)):
        panel(ax, R[clave], series, titulo, xlabel, logx)
    h, l = axs[0].get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", ncol=3, frameon=False,
               bbox_to_anchor=(0.5, -0.02), labelcolor=INK2)
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    fig.savefig(f"graficas/{nombre}.png", dpi=200)
    plt.close(fig)


ALL3 = ["naive", "memo", "tab"]
MT = ["memo", "tab"]

figura("mochila",
       ("mochila_exp", ALL3, "Mochila: n pequeño (ingenua termina)", "n (objetos)", False),
       ("mochila_pd", MT, "Mochila: n grande (W = 25n)", "n (objetos)", False))
figura("cambio",
       ("cambio_exp", ALL3, "Cambio: montos pequeños", "monto", False),
       ("cambio_pd", MT, "Cambio: montos grandes", "monto", True))
figura("lcsq",
       ("lcsq_peor", ALL3, "LCSq peor caso (sin coincidencias)", "longitud n de cada cadena", False),
       ("lcsq_pd", MT, "LCSq: cadenas aleatorias grandes", "longitud n de cada cadena", False))
figura("lcs",
       ("lcs_exp", ALL3, "LCS subcadena: cadenas aleatorias", "longitud n de cada cadena", False),
       ("lcs_pd", MT, "LCS subcadena: cadenas grandes", "longitud n de cada cadena", False))

# Peor caso de la subcadena: memoización (i,j,c) vs tabulación
fig, ax = plt.subplots(figsize=(4.6, 3.3))
panel(ax, R["lcs_peor"], MT, "LCS peor caso: 'AAAA…' vs 'AAAA…'", "longitud n de cada cadena")
ax.legend(frameon=False, labelcolor=INK2, fontsize=8)
fig.tight_layout()
fig.savefig("graficas/lcs_peor.png", dpi=200)
plt.close(fig)
print("graficas listas")
