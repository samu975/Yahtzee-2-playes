import time
import matplotlib.pyplot as plt
from collections import Counter

class LCG:
    def __init__(self, seed=None):
        self.m = 2**31 - 1
        self.a = 1103515245
        self.c = 12345
        self.state = seed if seed is not None else int(time.time() * 1000)

    def next_value(self):
        self.state = (self.a * self.state + self.c) % self.m
        return self.state

    def randint(self, a, b):
        """Entero uniforme en [a, b]."""
        return a + self.next_value() % (b - a + 1)


# Visualización ASCII de dados
DADO_ASCII = {
    1: ["┌─────┐", "│     │", "│  ●  │", "│     │", "└─────┘"],
    2: ["┌─────┐", "│ ●   │", "│     │", "│   ● │", "└─────┘"],
    3: ["┌─────┐", "│ ●   │", "│  ●  │", "│   ● │", "└─────┘"],
    4: ["┌─────┐", "│ ● ● │", "│     │", "│ ● ● │", "└─────┘"],
    5: ["┌─────┐", "│ ● ● │", "│  ●  │", "│ ● ● │", "└─────┘"],
    6: ["┌─────┐", "│ ● ● │", "│ ● ● │", "│ ● ● │", "└─────┘"],
}


def display_dice(values, held=None):
    """Imprime los 5 dados en ASCII con estado de retención."""
    if held is None:
        held = [False] * len(values)
    indices = ""
    for i in range(len(values)):
        estado = "[FIJO] " if held[i] else f" Dado {i+1}"
        indices += f"  {estado}  "
    print(indices)
    for row in range(5):
        print("".join(DADO_ASCII[v][row] + "  " for v in values))
    print()



# Categorías de puntuación
CATEGORIAS = [
    "Ases", "Doses", "Treses", "Cuatros", "Cincos", "Seises",
    "Tres Iguales", "Cuatro Iguales", "Full House",
    "Escalera Corta", "Escalera Larga", "Yahtzee", "Chance"
]


def calculate_score(category_index, dice):
    """
    Calcula el puntaje de una categoría dado un set de 5 dados.
    category_index: 0-12
    dice: lista de 5 enteros en [1,6]
    """
    counts = Counter(dice)

    if 0 <= category_index <= 5:
        face = category_index + 1
        return dice.count(face) * face

    if category_index == 6:   # Tres Iguales
        return sum(dice) if max(counts.values()) >= 3 else 0

    if category_index == 7:   # Cuatro Iguales
        return sum(dice) if max(counts.values()) >= 4 else 0

    if category_index == 8:   # Full House
        return 25 if sorted(counts.values()) == [2, 3] else 0

    if category_index == 9:   # Escalera Corta (4 consecutivos)
        unique = sorted(set(dice))
        for i in range(len(unique) - 3):
            seg = unique[i:i+4]
            if all(seg[j+1] - seg[j] == 1 for j in range(3)):
                return 30
        return 0

    if category_index == 10:  # Escalera Larga (5 consecutivos)
        unique = sorted(set(dice))
        return 40 if len(unique) == 5 and unique[-1] - unique[0] == 4 else 0

    if category_index == 11:  # Yahtzee
        return 50 if max(counts.values()) == 5 else 0

    if category_index == 12:  # Chance
        return sum(dice)

    return 0



# Clase principal: YahtzeeGame
class YahtzeeGame:
    NUM_DADOS        = 5
    MAX_LANZAMIENTOS = 3
    NUM_RONDAS       = 13
    BONO_UMBRAL      = 63
    BONO_VALOR       = 35

    def __init__(self, nombre_j1="Jugador 1", nombre_j2="Jugador 2", seed=None):
        self.jugadores = [nombre_j1, nombre_j2]
        self.rng = LCG(seed=seed)
        self.puntajes = [[None] * self.NUM_RONDAS for _ in range(2)]
        self.dados = [0] * self.NUM_DADOS

    def roll_dice(self, held=None):
        if held is None:
            held = [False] * self.NUM_DADOS
        for i in range(self.NUM_DADOS):
            if not held[i]:
                self.dados[i] = self.rng.randint(1, 6)
        return list(self.dados)

    def display_scores(self):
        ancho = 22
        print()
        print("=" * (ancho + 20))
        print(f"{'CATEGORÍA':>{ancho}} │ {self.jugadores[0]:^8} │ {self.jugadores[1]:^8}")
        print("-" * (ancho + 20))
        for i, cat in enumerate(CATEGORIAS):
            if i == 6:
                print("-" * (ancho + 20))
            p0 = f"{self.puntajes[0][i]:>5}" if self.puntajes[0][i] is not None else "  ---"
            p1 = f"{self.puntajes[1][i]:>5}" if self.puntajes[1][i] is not None else "  ---"
            print(f"{i+1:2}. {cat:>{ancho-4}} │ {p0:^8} │ {p1:^8}")
        print("=" * (ancho + 20))

    def _pedir_retencion(self):
        while True:
            entrada = input("¿Dados a retener? (ej: 1 3) | ENTER=ninguno | 'todo'=todos: ").strip().lower()
            if entrada == "":
                return [False] * self.NUM_DADOS
            if entrada == "todo":
                return [True] * self.NUM_DADOS
            try:
                indices = [int(x) - 1 for x in entrada.split()]
                if all(0 <= idx < self.NUM_DADOS for idx in indices):
                    held = [False] * self.NUM_DADOS
                    for idx in indices:
                        held[idx] = True
                    return held
                print(f"  Números entre 1 y {self.NUM_DADOS}.")
            except ValueError:
                print("  Entrada inválida.")

    def _pedir_categoria(self, jugador_idx):
        disponibles = [i for i in range(self.NUM_RONDAS) if self.puntajes[jugador_idx][i] is None]
        print("\nCategorías disponibles:")
        for i in disponibles:
            pts = calculate_score(i, self.dados)
            print(f"  {i+1:2}. {CATEGORIAS[i]:<18} → {pts} pts")
        while True:
            try:
                eleccion = int(input("\nElige el número de categoría: ")) - 1
                if eleccion in disponibles:
                    return eleccion
                print("  Categoría inválida o ya usada.")
            except ValueError:
                print("  Ingresa un número válido.")

    def play_turn(self, jugador_idx):
        nombre = self.jugadores[jugador_idx]
        print(f"\n{'*'*50}\n  Turno de: {nombre}\n{'*'*50}")
        held = [False] * self.NUM_DADOS
        for lanzamiento in range(1, self.MAX_LANZAMIENTOS + 1):
            self.roll_dice(held)
            print(f"\n--- Lanzamiento {lanzamiento} ---")
            display_dice(self.dados, held)
            print(f"Valores: {self.dados}  |  Suma: {sum(self.dados)}")
            if lanzamiento < self.MAX_LANZAMIENTOS:
                held = self._pedir_retencion()
                if all(held):
                    print("Todos los dados retenidos.")
                    break
        cat_idx = self._pedir_categoria(jugador_idx)
        puntos = calculate_score(cat_idx, self.dados)
        self.puntajes[jugador_idx][cat_idx] = puntos
        print(f"\n>> {nombre} anota {puntos} pts en '{CATEGORIAS[cat_idx]}'")

    def calcular_totales(self):
        totales = []
        for j in range(2):
            sup  = sum(self.puntajes[j][i] or 0 for i in range(6))
            inf  = sum(self.puntajes[j][i] or 0 for i in range(6, 13))
            bono = self.BONO_VALOR if sup >= self.BONO_UMBRAL else 0
            totales.append((sup, bono, inf, sup + bono + inf))
        return totales

    def _mostrar_resultado_final(self):
        totales = self.calcular_totales()
        print("\n" + "═"*54)
        print("  RESULTADOS FINALES".center(54))
        print("═"*54)
        print(f"  {'Categoría':<20} │ {self.jugadores[0]:^12} │ {self.jugadores[1]:^12}")
        print("-"*54)
        for i, cat in enumerate(CATEGORIAS):
            p0 = self.puntajes[0][i] or 0
            p1 = self.puntajes[1][i] or 0
            print(f"  {cat:<20} │ {p0:^12} │ {p1:^12}")
        print("-"*54)
        etiquetas = [("Sección Superior",0),("Bono (>=63)",1),("Sección Inferior",2),("TOTAL",3)]
        for label, idx in etiquetas:
            print(f"  {label:<20} │ {totales[0][idx]:^12} │ {totales[1][idx]:^12}")
        print("═"*54)
        t0, t1 = totales[0][3], totales[1][3]
        if t0 > t1:
            print(f"\n  *** GANADOR: {self.jugadores[0]} con {t0} pts ***")
        elif t1 > t0:
            print(f"\n  *** GANADOR: {self.jugadores[1]} con {t1} pts ***")
        else:
            print(f"\n  *** EMPATE: ambos con {t0} pts ***")

    def play_game(self):
        print("\n" + "═"*50)
        print("  YAHTZEE — 2 Jugadores".center(50))
        print(f"  {self.jugadores[0]} vs {self.jugadores[1]}".center(50))
        print("═"*50)
        for ronda in range(1, self.NUM_RONDAS + 1):
            print(f"\n{'='*10} RONDA {ronda}/{self.NUM_RONDAS} {'='*10}")
            self.display_scores()
            for j in range(2):
                self.play_turn(j)
        self._mostrar_resultado_final()



# Gráficas post-partida
def generar_graficas(juego):
    totales = juego.calcular_totales()
    nombre1, nombre2 = juego.jugadores
    p0 = [juego.puntajes[0][i] or 0 for i in range(13)]
    p1 = [juego.puntajes[1][i] or 0 for i in range(13)]
    x  = range(13)
    w  = 0.35

    fig, axes = plt.subplots(1, 2, figsize=(16, 6))

    # Gráfico 1: puntaje por categoría
    ax1 = axes[0]
    b0 = ax1.bar([i - w/2 for i in x], p0, w, label=nombre1, color='steelblue', edgecolor='white')
    b1 = ax1.bar([i + w/2 for i in x], p1, w, label=nombre2, color='coral',     edgecolor='white')
    ax1.set_xticks(list(x))
    ax1.set_xticklabels(CATEGORIAS, rotation=45, ha='right', fontsize=8)
    ax1.set_ylabel('Puntos')
    ax1.set_title('Puntaje por Categoría')
    ax1.legend()
    ax1.grid(axis='y', alpha=0.3)
    ax1.axvline(x=5.5, color='gray', linestyle='--', alpha=0.5)
    for bar in list(b0) + list(b1):
        h = bar.get_height()
        if h > 0:
            ax1.text(bar.get_x() + bar.get_width()/2, h + 0.3, str(int(h)),
                     ha='center', va='bottom', fontsize=7)

    # Gráfico 2: resumen de puntajes
    ax2 = axes[1]
    etiq = ['Secc. Superior', 'Bono', 'Secc. Inferior', 'TOTAL']
    v0 = list(totales[0])
    v1 = list(totales[1])
    x2 = range(4)
    ax2.bar([i - w/2 for i in x2], v0, w, label=nombre1, color='steelblue', edgecolor='white')
    ax2.bar([i + w/2 for i in x2], v1, w, label=nombre2, color='coral',     edgecolor='white')
    for i, (a, b) in enumerate(zip(v0, v1)):
        ax2.text(i - w/2, a + 0.5, str(a), ha='center', va='bottom', fontsize=9)
        ax2.text(i + w/2, b + 0.5, str(b), ha='center', va='bottom', fontsize=9)
    ax2.set_xticks(list(x2))
    ax2.set_xticklabels(etiq)
    ax2.set_ylabel('Puntos')
    ax2.set_title('Resumen de Puntajes')
    ax2.legend()
    ax2.grid(axis='y', alpha=0.3)

    plt.tight_layout()
    plt.savefig('yahtzee_resultados.png', dpi=150, bbox_inches='tight')
    plt.show()
    print("Gráfico guardado: yahtzee_resultados.png")

    # Gráfico 3: verificación de uniformidad del LCG
    N = 60000
    rng_analisis = LCG()
    muestras = [rng_analisis.randint(1, 6) for _ in range(N)]
    frecuencias = Counter(muestras)
    caras   = sorted(frecuencias.keys())
    conteos = [frecuencias[c] for c in caras]
    esperado = N / 6

    fig, ax = plt.subplots(figsize=(8, 5))
    bars = ax.bar(caras, conteos, color='mediumseagreen', edgecolor='white', width=0.6)
    ax.axhline(y=esperado, color='red', linestyle='--', linewidth=1.5,
               label=f'Esperado = {esperado:.0f}')
    for bar, cnt in zip(bars, conteos):
        ax.text(bar.get_x() + bar.get_width()/2, cnt + 50, f"{cnt/N*100:.1f}%",
                ha='center', va='bottom', fontsize=10)
    ax.set_xlabel('Cara del dado')
    ax.set_ylabel('Frecuencia absoluta')
    ax.set_title(f'Distribución LCG — {N:,} lanzamientos\nP(X=k) ≈ 1/6 ≈ 16.67%')
    ax.set_xticks(caras)
    ax.legend()
    ax.grid(axis='y', alpha=0.3)
    plt.tight_layout()
    plt.savefig('yahtzee_distribucion.png', dpi=150, bbox_inches='tight')
    plt.show()

    print(f"\nDistribución LCG — {N:,} lanzamientos:")
    print(f"Desviación respecto al esperado ({esperado:.0f}):")
    for c in caras:
        desv = abs(frecuencias[c] - esperado) / esperado * 100
        print(f"  Cara {c}: {frecuencias[c]:5d}  desviación = {desv:.2f}%")
    print("Gráfico guardado: yahtzee_distribucion.png")



# Punto de entrada
if __name__ == "__main__":
    nombre1 = input("Nombre del Jugador 1: ").strip() or "Jugador 1"
    nombre2 = input("Nombre del Jugador 2: ").strip() or "Jugador 2"

    juego = YahtzeeGame(nombre_j1=nombre1, nombre_j2=nombre2)
    juego.play_game()
    generar_graficas(juego)
