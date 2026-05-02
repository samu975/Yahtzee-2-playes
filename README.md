# Yahtzee — Simulación en Python

Implementación del juego de dados **Yahtzee** para 2 jugadores, ejecutable desde consola. El programa usa un **Generador Congruencial Lineal (LCG)** como fuente de aleatoriedad en lugar de la librería estándar `random`.

## Requisitos

- Python 3.8 o superior
- `matplotlib` (solo para las gráficas al final)

Instalar dependencias:

```bash
pip install matplotlib
```

## Cómo ejecutar

```bash
python yahtzee.py
```

El programa pedirá los nombres de los dos jugadores y comenzará la partida.

## Cómo se juega

Yahtzee se juega en **13 rondas** (una por cada categoría de puntuación). Esta simulación corre **3 rondas** a modo de ejemplo para demostrar el funcionamiento del programa. En cada ronda, cada jugador:

1. **Lanza 5 dados** (hasta 3 veces por turno).
2. Después de cada lanzamiento (excepto el último), puede **retener** los dados que quiera escribiendo sus números separados por espacios (ej: `1 3 5`), presionar **ENTER** para no retener ninguno, o escribir `todo` para retener todos.
3. Al terminar los lanzamientos, elige **una categoría** de puntuación donde anotar el resultado. Cada categoría solo puede usarse una vez.

### Categorías de puntuación

| # | Categoría        | Puntuación |
|---|------------------|------------|
| 1 | Ases             | Suma de todos los 1 |
| 2 | Doses            | Suma de todos los 2 |
| 3 | Treses           | Suma de todos los 3 |
| 4 | Cuatros          | Suma de todos los 4 |
| 5 | Cincos           | Suma de todos los 5 |
| 6 | Seises           | Suma de todos los 6 |
| 7 | Tres Iguales     | Suma de todos los dados (si hay al menos 3 iguales) |
| 8 | Cuatro Iguales   | Suma de todos los dados (si hay al menos 4 iguales) |
| 9 | Full House       | 25 pts (3 de un tipo + 2 de otro) |
| 10 | Escalera Corta  | 30 pts (4 dados consecutivos) |
| 11 | Escalera Larga  | 40 pts (5 dados consecutivos) |
| 12 | Yahtzee         | 50 pts (5 dados iguales) |
| 13 | Chance          | Suma de todos los dados |

**Bono sección superior:** si la suma de las categorías 1–6 llega a 63 o más, se suman 35 puntos extra.

## Generador Congruencial Lineal (LCG)

Los dados se generan con la recurrencia:

```
Xn+1 = (a · Xn + c) mod m
```

Con parámetros ANSI C: `m = 2^31 − 1`, `a = 1103515245`, `c = 12345`.

## Salida al finalizar

Al terminar la partida se muestran dos gráficas y se guardan como imágenes:

- `yahtzee_resultados.png` — Puntaje por categoría y resumen final de ambos jugadores.
- `yahtzee_distribucion.png` — Verificación empírica de la uniformidad del LCG con 60,000 lanzamientos.
