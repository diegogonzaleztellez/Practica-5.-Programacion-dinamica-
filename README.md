# Práctica 5: Programación Dinámica

**Alumno:** Gonzalez Tellez Diego | **Grupo:** 3CV4
**Materia:** Análisis y Diseño de Algoritmos | **Profesor:** Andres Garcia Floriano
**Escuela:** Escuela Superior de Cómputo, Instituto Politécnico Nacional

Cuatro problemas, cada uno en tres versiones (recursividad ingenua, memoización y tabulación):

| Archivo | Contenido |
|---|---|
| `knapsack.py` | Mochila 0/1 + reconstrucción + heurística voraz (para comparar) |
| `coin_change.py` | Cambio (mínimo de monedas) + reconstrucción + voraz |
| `lcs.py` | LCSq (subsecuencia) y LCS (subcadena) + reconstrucción |
| `test_correctness.py` | 17 pruebas de optimalidad (casos conocidos, bordes, fuerza bruta) |
| `benchmark.py` | Mide tiempos y escribe `resultados.json` |
| `make_charts.py`, `make_report.py` | Generan las gráficas y `reporte_practica5.pdf` |

## Uso

Solo requiere Python 3 (el reporte usa además `matplotlib` y `reportlab`).

```bash
python3 test_correctness.py     # optimalidad
python3 benchmark.py            # eficiencia (~1.5 min)
python3 make_charts.py && python3 make_report.py
```

Ejemplo:

```python
from knapsack import knapsack_tab
knapsack_tab([10, 20, 30], [60, 100, 120], 50)   # 220
```
