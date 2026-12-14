import random
import copy
import time

# ESTRUCTURAS DE DATOS GLOBALES

estadisticas = {
    "partidas_jugadas": 0,
    "partidas_ganadas": 0,
    "mejor_tiempo_facil": None,
    "mejor_tiempo_medio": None,
    "mejor_tiempo_dificil": None,
    "errores_totales": 0
}

# Tablero base resuelto (9x9)
TABLERO_BASE = [
    [5, 3, 4, 6, 7, 8, 9, 1, 2],
    [6, 7, 2, 1, 9, 5, 3, 4, 8],
    [1, 9, 8, 3, 4, 2, 5, 6, 7],
    [8, 5, 9, 7, 6, 1, 4, 2, 3],
    [4, 2, 6, 8, 5, 3, 7, 9, 1],
    [7, 1, 3, 9, 2, 4, 8, 5, 6],
    [9, 6, 1, 5, 3, 7, 2, 8, 4],
    [2, 8, 7, 4, 1, 9, 6, 3, 5],
    [3, 4, 5, 2, 8, 6, 1, 7, 9]
]

# FUNCIONES YA IMPLEMENTADAS (AVANCE INICIAL)

def imprimir_tablero(tablero):
    """Muestra el tablero 9x9 en consola con divisiones de cuadrantes 3x3."""
    print("\n    1 2 3   4 5 6   7 8 9")
    print("  +-------+-------+-------+")
    for i in range(9):
        fila_str = f"{i + 1} | "
        for j in range(9):
            valor = tablero[i][j]
            celda = str(valor) if valor != 0 else "."
            fila_str += celda + " "
            if (j + 1) % 3 == 0:
                fila_str += "| "
        print(fila_str)
        if (i + 1) % 3 == 0:
            print("  +-------+-------+-------+")


def es_valido(tablero, fila, col, num):
    """Verifica si colocar 'num' en (fila, col) cumple las reglas del Sudoku."""
    # Revisar fila
    if num in tablero[fila]:
        return False

    # Revisar columna
    for i in range(9):
        if tablero[i][col] == num:
            return False

    # Revisar subcuadricula 3x3
    inicio_fila = (fila // 3) * 3
    inicio_col = (col // 3) * 3
    for i in range(inicio_fila, inicio_fila + 3):
        for j in range(inicio_col, inicio_col + 3):
            if tablero[i][j] == num:
                return False

    return True


def generar_tablero(dificultad):
    """
    Genera un tablero jugable ocultando celdas segun la dificultad:
    - 'facil': quita 30 numeros
    - 'medio': quita 42 numeros
    - 'dificil': quita 52 numeros
    Retorna: (tablero_juego, tablero_inicial)
    """
    tablero_juego = copy.deepcopy(TABLERO_BASE)

    # Mezclar filas dentro de cada bloque de 3 para variar el tablero
    for bloque in range(0, 9, 3):
        subfilas = tablero_juego[bloque:bloque + 3]
        random.shuffle(subfilas)
        tablero_juego[bloque:bloque + 3] = subfilas

    if dificultad == "facil":
        vacios = 30
    elif dificultad == "medio":
        vacios = 42
    else:
        vacios = 52

    eliminados = 0
    while eliminados < vacios:
        f = random.randint(0, 8)
        c = random.randint(0, 8)
        if tablero_juego[f][c] != 0:
            tablero_juego[f][c] = 0
            eliminados += 1

    tablero_inicial = copy.deepcopy(tablero_juego)
    return tablero_juego, tablero_inicial


# ============================================
# FUNCIONES PENDIENTES POR COMPLETAR
# ============================================

def tablero_completo(tablero):
    """
    Verifica si ya no quedan ceros (0) en el tablero.
    Debe retornar True si esta lleno, False si aun faltan celdas.
    """
    pass


def jugar_partida(dificultad, estadisticas):
    """
    Controla el ciclo de una partida:
    - Genera el tablero con generar_tablero(dificultad)
    - Toma el tiempo inicial con time.time()
    - Pide fila (1-9), columna (1-9) y numero (1-9) o 0 para rendirse
    - Verifica que la celda no sea fija (tablero_inicial[f][c] == 0)
    - Valida el movimiento con es_valido() y cuenta errores
    - Actualiza estadisticas al ganar (partidas_ganadas y mejor_tiempo)
    """
    pass


def dar_pista(tablero_juego, tablero_inicial):
    """
    (Opcional / Extra) Busca una celda vacia y coloca un numero valido.
    """
    pass

def _formatear_tiempo(tiempo):
    if tiempo is None:
        return "Sin registro"
    return f"{tiempo:.2f} s"


def mostrar_estadisticas(estadisticas):
    jugadas = estadisticas.get("partidas_jugadas", 0)
    ganadas = estadisticas.get("partidas_ganadas", 0)
    errores = estadisticas.get("errores_totales", 0)

    t_facil = _formatear_tiempo(estadisticas.get("mejor_tiempo_facil"))
    t_medio = _formatear_tiempo(estadisticas.get("mejor_tiempo_medio"))
    t_dificil = _formatear_tiempo(estadisticas.get("mejor_tiempo_dificil"))

    print("\n--- ESTADISTICAS ---")
    print(f"Partidas jugadas : {jugadas}")
    print(f"Partidas ganadas : {ganadas}")
    print(f"Errores totales  : {errores}")
    print("Mejores tiempos:")
    print(f"  - Facil   : {t_facil}")
    print(f"  - Medio   : {t_medio}")
    print(f"  - Dificil : {t_dificil}")
 


# ============================================
# MENU PRINCIPAL
# ============================================

def seleccionar_dificultad():
    while True:
        print("\n--- SELECCIONAR DIFICULTAD ---")
        print("1. Facil")
        print("2. Medio")
        print("3. Dificil")
        op = input("Elige una opcion (1-3): ").strip()
        if op == "1":
            return "facil"
        elif op == "2":
            return "medio"
        elif op == "3":
            return "dificil"
        print("Opcion invalida.")


def main():
    while True:
        print("\n========================================")
        print("         SUDOKU - PROYECTO FINAL        ")
        print("========================================")
        print("1. Nueva partida")
        print("2. Ver estadisticas")
        print("3. Salir")

        opcion = input("Seleccione una opcion: ").strip()

        if opcion == "1":
            dificultad = seleccionar_dificultad()
            jugar_partida(dificultad, estadisticas)
        elif opcion == "2":
            mostrar_estadisticas(estadisticas)
        elif opcion == "3":
            print("Gracias por jugar. Hasta luego!")
            break
        else:
            print("Opcion invalida.")


if __name__ == "__main__":
    main()
