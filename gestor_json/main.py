# main_verificacion.py
from pathlib import Path
from gestor_json import Provider

def main():
    """
    🔹 Programa de verificación de un archivo de repositorio JSON.

    ¿Qué hace este script?
    1. Inicializa el sistema de repositorios (Provider).
    2. Revisa si el archivo de datos para un símbolo/timeframe ya existe.
    3. Si no existe → lo crea automáticamente con metadata base.
    4. Si existe → lo abre y muestra información de metadata.
    """

    # --- Paso 1: Definir parámetros básicos ---
    # Aquí decimos dónde se guardan los archivos (base_dir),
    # qué par de trading queremos (simbolo) y en qué timeframe.
    base_dir = Path("acceso_datos/cache")
    simbolo = "BTCUSDT"
    timeframe = "1h"

    # --- Paso 2: Inicializar Provider ---
    # Provider es el "administrador central" que sabe cómo crear
    # y devolver repositorios de datos. Antes de pedir un repo,
    # debemos inicializarlo con la carpeta base donde guardará archivos.
    Provider.init(str(base_dir))

    # --- Paso 3: Calcular la ruta del archivo esperado ---
    # Los repositorios se guardan en carpetas organizadas como:
    # acceso_datos/cache/{SIMBOLO}/{TIMEFRAME}.json
    ruta = base_dir / simbolo / f"{timeframe}.json"

    # --- Paso 4: Verificar si el archivo ya existe ---
    # Tenemos dos escenarios posibles:
    #   - Caso A: no existe → se crea un archivo nuevo con metadata base.
    #   - Caso B: ya existe → lo abrimos y mostramos la información que contiene.
    if not ruta.exists():
        # Caso A: el archivo no existe
        print("El archivo no existe. Creando con metadata base...")
        repo = Provider.repo(simbolo, timeframe)   # Se crea el repositorio
        repo.guardar()                             # Se guarda en disco
        print("Archivo creado en:", ruta)
        print("Metadata inicial:", repo.obtener_metadata())
    else:
        # Caso B: el archivo ya existe
        print("El archivo ya existe. Leyendo metadata...")
        repo = Provider.repo(simbolo, timeframe)   # Se abre el repositorio
        print("Metadata actual:", repo.obtener_metadata())
        print("Total de filas:", repo.obtener_metadata().get("total_rows"))

# --- Punto de entrada del script ---
# Esto asegura que el código solo se ejecute cuando se corre este archivo
# directamente, y no si se importa como módulo desde otro script.
if __name__ == "__main__":
    main()
