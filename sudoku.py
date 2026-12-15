import copy
import json
import os
import random
import time
from typing import List, Optional, Tuple


# Habilita colores ANSI en terminales de Windows
if os.name == "nt":
    os.system("")


class Colores:
    """Códigos ANSI para dar formato visual a la consola."""
    RESET = "\033[0m"
    NEGRITA = "\033[1m"
    CIAN = "\033[96m"      # Números fijos del tablero
    VERDE = "\033[92m"     # Números ingresados por el jugador
    AMARILLO = "\033[93m"  # Pistas y advertencias
    ROJO = "\033[91m"      # Errores y pérdida de vidas
    GRIS = "\033[90m"      # Bordes internos


def limpiar_pantalla() -> None:
    """Limpia la consola según el sistema operativo."""
    os.system("cls" if os.name == "nt" else "clear")


def formatear_tiempo(segundos: float) -> str:
    """Convierte segundos a formato MM:SS."""
    mins = int(segundos // 60)
    segs = int(segundos % 60)
    return f"{mins:02d}:{segs:02d}"


class GestorEstadisticas:
    """Administra y persiste las estadísticas del jugador en un archivo JSON."""

    def __init__(self, archivo: str = "sudoku_stats.json") -> None:
        self.archivo = archivo
        self.datos = self._cargar()

    def _cargar(self) -> dict:
        estructura_base = {
            "jugadas": 0,
            "ganadas": 0,
            "perdidas": 0,
            "pistas_usadas": 0,
            "mejores_tiempos": {
                "Fácil": None,
                "Medio": None,
                "Difícil": None,
            },
        }
        if not os.path.exists(self.archivo):
            return estructura_base
        try:
            with open(self.archivo, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError):
            return estructura_base

    def guardar(self) -> None:
        with open(self.archivo, "w", encoding="utf-8") as f:
            json.dump(self.datos, f, indent=4, ensure_ascii=False)

    def registrar_victoria(self, dificultad: str, tiempo: float, pistas: int) -> bool:
        """Registra una victoria y retorna True si se rompió el récord de tiempo."""
        self.datos["jugadas"] += 1
        self.datos["ganadas"] += 1
        self.datos["pistas_usadas"] += pistas

        mejor_actual = self.datos["mejores_tiempos"].get(dificultad)
        nuevo_record = False
        if mejor_actual is None or tiempo < mejor_actual:
            self.datos["mejores_tiempos"][dificultad] = round(tiempo, 2)
            nuevo_record = True

        self.guardar()
        return nuevo_record

    def registrar_derrota(self, pistas: int) -> None:
        self.datos["jugadas"] += 1
        self.datos["perdidas"] += 1
        self.datos["pistas_usadas"] += pistas
        self.guardar()

    def mostrar(self) -> None:
        limpiar_pantalla()
        jugadas = self.datos["jugadas"]
        ganadas = self.datos["ganadas"]
        tasa = (ganadas / jugadas * 100) if jugadas > 0 else 0.0

        print(f"{Colores.NEGRITA}{Colores.CIAN}==========================================")
        print("         ESTADÍSTICAS DE JUEGO")
        print(f"=========================================={Colores.RESET}")
        print(f"  Partidas jugadas   : {jugadas}")
        print(f"  Partidas ganadas   : {Colores.VERDE}{ganadas}{Colores.RESET}")
        print(f"  Partidas perdidas  : {Colores.ROJO}{self.datos['perdidas']}{Colores.RESET}")
        print(f"  Tasa de victoria   : {tasa:.1f}%")
        print(f"  Pistas totales     : {self.datos['pistas_usadas']}")
        print(f"\n{Colores.NEGRITA}  Mejores tiempos por dificultad:{Colores.RESET}")
        for dif, tiempo in self.datos["mejores_tiempos"].items():
            texto_t = formatear_tiempo(tiempo) if tiempo is not None else "Sin récord"
            print(f"   - {dif:<8}: {Colores.AMARILLO}{texto_t}{Colores.RESET}")
        print(f"{Colores.CIAN}=========================================={Colores.RESET}")
        input("\nPresiona ENTER para volver al menú...")


class GeneradorSudoku:
    """Genera tableros válidos de Sudoku 9x9 usando Backtracking."""

    @staticmethod
    def es_valido(tablero: List[List[int]], fila: int, col: int, num: int) -> bool:
        """Verifica si colocar 'num' en (fila, col) cumple las reglas del Sudoku."""
        # Verificar fila y columna
        for i in range(9):
            if tablero[fila][i] == num or tablero[i][col] == num:
                return False

        # Verificar subcuadrícula 3x3
        inicio_fila = (fila // 3) * 3
        inicio_col = (col // 3) * 3
        for r in range(inicio_fila, inicio_fila + 3):
            for c in range(inicio_col, inicio_col + 3):
                if tablero[r][c] == num:
                    return False
        return True

    @classmethod
    def _llenar_tablero(cls, tablero: List[List[int]]) -> bool:
        """Algoritmo recursivo de Backtracking para completar el tablero."""
        for fila in range(9):
            for col in range(9):
                if tablero[fila][col] == 0:
                    numeros = list(range(1, 10))
                    random.shuffle(numeros)
                    for num in numeros:
                        if cls.es_valido(tablero, fila, col, num):
                            tablero[fila][col] = num
                            if cls._llenar_tablero(tablero):
                                return True
                            tablero[fila][col] = 0
                    return False
        return True

    @classmethod
    def generar_partida(cls, casillas_vacias: int) -> Tuple[List[List[int]], List[List[int]]]:
        """Retorna (tablero_jugable, tablero_solucion)."""
        solucion = [[0 for _ in range(9)] for _ in range(9)]

        # Optimización: llenar primero las 3 cajas diagonales 3x3 (son independientes)
        for k in range(0, 9, 3):
            nums = list(range(1, 10))
            random.shuffle(nums)
            idx = 0
            for r in range(k, k + 3):
                for c in range(k, k + 3):
                    solucion[r][c] = nums[idx]
                    idx += 1

        # Resolver el resto del tablero
        cls._llenar_tablero(solucion)

        # Copiar solución y eliminar casillas según la dificultad
        tablero_juego = copy.deepcopy(solucion)
        coordenadas = [(r, c) for r in range(9) for c in range(9)]
        random.shuffle(coordenadas)

        for r, c in coordenadas[:casillas_vacias]:
            tablero_juego[r][c] = 0

        return tablero_juego, solucion


class PartidaSudoku:
    """Controla el estado, reglas, interfaz e interacción de una partida activa."""

    DIFICULTADES = {
        "1": ("Fácil", 30),
        "2": ("Medio", 42),
        "3": ("Difícil", 52),
    }

    def __init__(self, dificultad_clave: str, stats: GestorEstadisticas) -> None:
        self.dificultad, vacias = self.DIFICULTADES[dificultad_clave]
        self.stats = stats
        self.tablero, self.solucion = GeneradorSudoku.generar_partida(vacias)

        # Matriz booleana para saber qué celdas son fijas (no editables)
        self.es_fija = [[self.tablero[r][c] != 0 for c in range(9)] for r in range(9)]
        # Conjunto de coordenadas reveladas mediante pistas
        self.celdas_pista = set()

        self.vidas = 3
        self.pistas_disponibles = 3
        self.pistas_usadas = 0
        self.inicio_tiempo = time.time()
        self.mensaje = f"{Colores.CIAN}¡Partida iniciada! Completa el tablero.{Colores.RESET}"

    def _tiempo_transcurrido(self) -> float:
        return time.time() - self.inicio_tiempo

    def _tablero_completo(self) -> bool:
        return self.tablero == self.solucion

    def dibujar_tablero(self) -> None:
        """Renderiza el tablero 9x9 con coordenadas, colores y barra de estado."""
        limpiar_pantalla()
        corazones = f"{Colores.ROJO}{'♥ ' * self.vidas}{Colores.GRIS}{'♡ ' * (3 - self.vidas)}{Colores.RESET}"
        tiempo_str = formatear_tiempo(self._tiempo_transcurrido())

        print(f"{Colores.NEGRITA}SUDOKU [{self.dificultad.upper()}]{Colores.RESET}  |  "
              f"Vidas: {corazones} |  "
              f"Pistas: {Colores.AMARILLO}{self.pistas_disponibles}{Colores.RESET}  |  "
              f"Tiempo: {Colores.CIAN}{tiempo_str}{Colores.RESET}\n")

        print("     1 2 3   4 5 6   7 8 9")
        print(f"   {Colores.NEGRITA}+-------+-------+-------+{Colores.RESET}")

        for r in range(9):
            fila_str = f" {Colores.NEGRITA}{r + 1} |{Colores.RESET} "
            for c in range(9):
                val = self.tablero[r][c]
                if val == 0:
                    celda = f"{Colores.GRIS}.{Colores.RESET}"
                elif self.es_fija[r][c]:
                    celda = f"{Colores.CIAN}{Colores.NEGRITA}{val}{Colores.RESET}"
                elif (r, c) in self.celdas_pista:
                    celda = f"{Colores.AMARILLO}{Colores.NEGRITA}{val}{Colores.RESET}"
                else:
                    celda = f"{Colores.VERDE}{val}{Colores.RESET}"

                fila_str += celda + " "
                if (c + 1) % 3 == 0:
                    fila_str += f"{Colores.NEGRITA}|{Colores.RESET} "

            print(fila_str)
            if (r + 1) % 3 == 0:
                print(f"   {Colores.NEGRITA}+-------+-------+-------+{Colores.RESET}")

        print(f"\nEstado: {self.mensaje}")
        print(f"\n{Colores.GRIS}Comandos: [fila col num] ej. '1 4 9' | 'pista' | 'borrar f c' | 'rendirse' | 'salir'{Colores.RESET}")

    def usar_pista(self, fila: Optional[int] = None, col: Optional[int] = None) -> None:
        """Revela el número correcto en una celda específica o una aleatoria vacía."""
        if self.pistas_disponibles <= 0:
            self.mensaje = f"{Colores.ROJO}Ya no te quedan pistas disponibles.{Colores.RESET}"
            return

        if fila is not None and col is not None:
            if self.es_fija[fila][col] or self.tablero[fila][col] == self.solucion[fila][col]:
                self.mensaje = f"{Colores.AMARILLO}Esa casilla ya tiene el número correcto.{Colores.RESET}"
                return
            objetivo = (fila, col)
        else:
            vacias = [
                (r, c) for r in range(9) for c in range(9)
                if self.tablero[r][c] != self.solucion[r][c]
            ]
            if not vacias:
                return
            objetivo = random.choice(vacias)

        r, c = objetivo
        self.tablero[r][c] = self.solucion[r][c]
        self.celdas_pista.add((r, c))
        self.pistas_disponibles -= 1
        self.pistas_usadas += 1
        self.mensaje = (
            f"{Colores.AMARILLO}Pista aplicada en fila {r + 1}, columna {c + 1} "
            f"(valor: {self.solucion[r][c]}).{Colores.RESET}"
        )

    def colocar_numero(self, fila: int, col: int, num: int) -> None:
        """Valida e inserta un número ingresado por el jugador."""
        if self.es_fija[fila][col] or (fila, col) in self.celdas_pista:
            self.mensaje = f"{Colores.AMARILLO}No puedes modificar una casilla fija o revelada por pista.{Colores.RESET}"
            return

        if self.solucion[fila][col] == num:
            self.tablero[fila][col] = num
            self.mensaje = f"{Colores.VERDE}¡Correcto! Número {num} colocado en ({fila + 1}, {col + 1}).{Colores.RESET}"
        else:
            self.vidas -= 1
            self.mensaje = (
                f"{Colores.ROJO}¡Incorrecto! El {num} no va en ({fila + 1}, {col + 1}). "
                f"Te quedan {self.vidas} vida(s).{Colores.RESET}"
            )

    def borrar_celda(self, fila: int, col: int) -> None:
        if self.es_fija[fila][col] or (fila, col) in self.celdas_pista:
            self.mensaje = f"{Colores.AMARILLO}No puedes borrar una casilla fija o una pista.{Colores.RESET}"
            return
        self.tablero[fila][col] = 0
        self.mensaje = f"Casilla ({fila + 1}, {col + 1}) borrada."

    def jugar(self) -> None:
        """Bucle principal de la partida."""
        while True:
            self.dibujar_tablero()

            # Verificar derrota
            if self.vidas <= 0:
                self.stats.registrar_derrota(self.pistas_usadas)
                print(f"\n{Colores.ROJO}{Colores.NEGRITA}¡GAME OVER! Te has quedado sin vidas.{Colores.RESET}")
                input("Presiona ENTER para volver al menú...")
                return

            # Verificar victoria
            if self._tablero_completo():
                tiempo_final = self._tiempo_transcurrido()
                es_record = self.stats.registrar_victoria(
                    self.dificultad, tiempo_final, self.pistas_usadas
                )
                print(f"\n{Colores.VERDE}{Colores.NEGRITA}¡FELICIDADES! Has resuelto el Sudoku en {formatear_tiempo(tiempo_final)}.{Colores.RESET}")
                if es_record:
                    print(f"{Colores.AMARILLO}★ ¡NUEVO RÉCORD EN DIFICULTAD {self.dificultad.upper()}! ★{Colores.RESET}")
                input("\nPresiona ENTER para volver al menú...")
                return

            entrada = input("\nTu jugada > ").strip().lower()
            if not entrada:
                continue

            partes = entrada.split()
            comando = partes[0]

            if comando in ("salir", "s"):
                confirmar = input("¿Seguro que deseas abandonar la partida? (s/n): ").strip().lower()
                if confirmar == "s":
                    return

            elif comando in ("rendirse", "r"):
                self.tablero = copy.deepcopy(self.solucion)
                self.stats.registrar_derrota(self.pistas_usadas)
                self.mensaje = f"{Colores.ROJO}Te rendiste. Mostrando solución completa.{Colores.RESET}"
                self.dibujar_tablero()
                input("\nPresiona ENTER para volver al menú...")
                return

            elif comando in ("pista", "p"):
                if len(partes) == 3:
                    try:
                        f, c = int(partes[1]) - 1, int(partes[2]) - 1
                        if 0 <= f < 9 and 0 <= c < 9:
                            self.usar_pista(f, c)
                        else:
                            self.mensaje = f"{Colores.ROJO}Coordenadas fuera de rango (1-9).{Colores.RESET}"
                    except ValueError:
                        self.mensaje = f"{Colores.ROJO}Uso correcto: 'pista' o 'pista fila col'.{Colores.RESET}"
                else:
                    self.usar_pista()

            elif comando in ("borrar", "b"):
                if len(partes) == 3:
                    try:
                        f, c = int(partes[1]) - 1, int(partes[2]) - 1
                        if 0 <= f < 9 and 0 <= c < 9:
                            self.borrar_celda(f, c)
                        else:
                            self.mensaje = f"{Colores.ROJO}Coordenadas fuera de rango (1-9).{Colores.RESET}"
                    except ValueError:
                        self.mensaje = f"{Colores.ROJO}Uso correcto: 'borrar fila col'.{Colores.RESET}"
                else:
                    self.mensaje = f"{Colores.ROJO}Indica fila y columna. Ejemplo: borrar 2 5{Colores.RESET}"

            elif len(partes) == 3:
                try:
                    f = int(partes[0]) - 1
                    c = int(partes[1]) - 1
                    num = int(partes[2])
                    if 0 <= f < 9 and 0 <= c < 9 and 1 <= num <= 9:
                        self.colocar_numero(f, c, num)
                    else:
                        self.mensaje = f"{Colores.ROJO}Valores permitidos: fila (1-9), columna (1-9), número (1-9).{Colores.RESET}"
                except ValueError:
                    self.mensaje = f"{Colores.ROJO}Entrada inválida. Usa formato: fila columna número (ej. 3 4 7).{Colores.RESET}"
            else:
                self.mensaje = f"{Colores.ROJO}Comando no reconocido. Escribe 'fila col num' o 'pista'.{Colores.RESET}"


def mostrar_instrucciones() -> None:
    limpiar_pantalla()
    print(f"{Colores.NEGRITA}{Colores.CIAN}==========================================")
    print("        INSTRUCCIONES Y CONTROLES")
    print(f"=========================================={Colores.RESET}")
    print("1. Objetivo: Llenar la cuadrícula 9x9 con números del 1 al 9")
    print("   sin repetir en la misma fila, columna o caja 3x3.")
    print("\n2. Cómo jugar:")
    print(f"   - Colocar número : Escribe {Colores.VERDE}fila columna número{Colores.RESET} (ej: 2 5 8)")
    print(f"   - Pedir pista    : Escribe {Colores.AMARILLO}pista{Colores.RESET} (aleatoria) o {Colores.AMARILLO}pista 2 5{Colores.RESET}")
    print("   - Borrar celda   : Escribe borrar fila columna (ej: borrar 2 5)")
    print("   - Rendirse       : Escribe rendirse para ver la solución")
    print("   - Salir          : Escribe salir para volver al menú")
    print("\n3. Reglas de penalización:")
    print(f"   - Tienes {Colores.ROJO}3 vidas{Colores.RESET}. Cada número incorrecto resta 1 vida.")
    print(f"   - Tienes {Colores.AMARILLO}3 pistas{Colores.RESET} máximas por partida.")
    print(f"{Colores.CIAN}=========================================={Colores.RESET}")
    input("\nPresiona ENTER para volver al menú...")


def seleccionar_dificultad() -> Optional[str]:
    limpiar_pantalla()
    print(f"{Colores.NEGRITA}{Colores.CIAN}==========================================")
    print("         SELECCIONA DIFICULTAD")
    print(f"=========================================={Colores.RESET}")
    print("  1. Fácil   (30 casillas vacías)")
    print("  2. Medio   (42 casillas vacías)")
    print("  3. Difícil (52 casillas vacías)")
    print("  4. Volver al menú principal")
    print(f"{Colores.CIAN}=========================================={Colores.RESET}")

    opcion = input("\nElige una opción (1-4): ").strip()
    if opcion in ("1", "2", "3"):
        return opcion
    return None


def menu_principal() -> None:
    stats = GestorEstadisticas()

    while True:
        limpiar_pantalla()
        print(f"{Colores.NEGRITA}{Colores.CIAN}==========================================")
        print("            SUDOKU EN CONSOLA")
        print(f"=========================================={Colores.RESET}")
        print("  1. Nueva partida")
        print("  2. Estadísticas y récords")
        print("  3. Instrucciones y controles")
        print("  4. Salir")
        print(f"{Colores.CIAN}=========================================={Colores.RESET}")

        opcion = input("\nSelecciona una opción (1-4): ").strip()

        if opcion == "1":
            dif = seleccionar_dificultad()
            if dif:
                partida = PartidaSudoku(dif, stats)
                partida.jugar()
        elif opcion == "2":
            stats.mostrar()
        elif opcion == "3":
            mostrar_instrucciones()
        elif opcion == "4":
            print("\n¡Gracias por jugar! Hasta pronto.")
            break
        else:
            input(f"\n{Colores.ROJO}Opción inválida.{Colores.RESET} Presiona ENTER para intentar de nuevo...")


if __name__ == "__main__":
    menu_principal()
