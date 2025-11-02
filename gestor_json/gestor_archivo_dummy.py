from pathlib import Path
from typing import Any, Dict
import json
class GestorArchivoJSONDummy:
    """
    🔹 Gestor "dummy" que simula acceso a archivos JSON sin tocar disco.

    - Útil en pruebas unitarias o entornos donde no queremos persistencia.
    - Los métodos imitan la API de GestorArchivoJSON, pero no hacen nada real.
    - Se pueden agregar prints/logs para depuración, o incluso un buffer en memoria.

    Uso típico:
        gestor = GestorArchivoJSONDummy("ruta/falsa.json")
        gestor.guardar({"metadata": {}, "data": []})  # No escribe en disco
        contenido = gestor.leer()  # Siempre {}
    """

    def __init__(self, ruta: str | Path):
        self.ruta = Path(ruta)

    # ---------------------------------------------------
    # 1) Verificación de existencia
    #    - En dummy siempre decimos que no existe.
    # ---------------------------------------------------
    def existe(self) -> bool:
        # ⚠️ Antes devolvías siempre False: Para habilitar la leer().
        return self.ruta.exists()

    # ---------------------------------------------------
    # 2) Lectura del archivo
    #    - En dummy devolvemos dict vacío.
    # ---------------------------------------------------
    def leer(self) -> Dict[str, Any]:
        print("💩 [Dummy] leer() → {}")
        return json.loads(self.ruta.read_text(encoding="utf-8"))

    # ---------------------------------------------------
    # 3) Escritura
    #    - En dummy no guardamos nada, solo simulamos.
    # ---------------------------------------------------
    def guardar(self, contenido: Dict[str, Any]) -> None:
        print("💩 [Dummy] guardar() ignorado, contenido recibido:")#, contenido
        # No hace nada
        return
