# gestor_archivo.py
import json, os, tempfile
from pathlib import Path
from typing import Any, Dict


class GestorArchivoJSON:
    """
    🔹 Gestor seguro para leer y escribir archivos JSON.
    - Encapsula la lógica de acceso a disco.
    - Usa escritura atómica (archivo temporal + replace) para evitar corrupciones.
    - Facilita verificar si un archivo existe y cargar su contenido.

    Uso típico:
        gestor = GestorArchivoJSON("cache/BTCUSDT/1h.json")
        if not gestor.existe():
            gestor.guardar({"metadata": {}, "data": []})
        contenido = gestor.leer()
    """

    def __init__(self, ruta: str | Path):
        """
        Inicializa el gestor con la ruta de un archivo JSON.

        Args:
            ruta: Ruta absoluta o relativa al archivo en disco.
        """
        self.ruta = Path(ruta)

    # =========================================================
    # 1) Verificación de existencia
    #    - Permite comprobar si el archivo ya está en disco.
    # =========================================================
    def existe(self) -> bool:
        """Devuelve True si el archivo existe en disco."""
        return self.ruta.exists()

    # =========================================================
    # 2) Lectura del archivo
    #    - Si el archivo no existe → retorna un dict vacío.
    #    - Si existe → parsea su contenido a diccionario Python.
    # =========================================================
    def leer(self) -> Dict[str, Any]:
        """
        Lee el contenido del archivo JSON.

        Returns:
            dict: Contenido del archivo, o vacío si no existe.
        """
        if not self.ruta.exists():
            return {}
        return json.loads(self.ruta.read_text(encoding="utf-8"))

    # =========================================================
    # 3) Escritura segura (atómica)
    #    - Serializa el contenido en JSON.
    #    - Usa un archivo temporal + os.replace para asegurar
    #      que nunca quede el archivo en estado corrupto.
    # =========================================================
    def guardar(self, contenido: Dict[str, Any]) -> None:
        """
        Guarda contenido en el archivo JSON de forma segura.

        Estrategia:
        - Se escribe primero en un archivo temporal.
        - Se fuerza a disco con fsync.
        - Se reemplaza el archivo final por el temporal.

        Args:
            contenido: Diccionario con datos a serializar en JSON.
        """
        # Crear carpeta si no existe
        self.ruta.parent.mkdir(parents=True, exist_ok=True)

        # Crear archivo temporal en el mismo directorio
        fd, tmp_path = tempfile.mkstemp(prefix=".tmp_", dir=str(self.ruta.parent))
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                # Volcado del contenido en formato JSON con indentación
                json.dump(contenido, f, ensure_ascii=False, indent=2)
                f.flush()
                os.fsync(f.fileno())
            # Reemplazo atómico: el temporal pasa a ser el archivo final
            os.replace(tmp_path, self.ruta)
        finally:
            # Limpieza: si quedó un temporal colgado, se intenta borrar
            if os.path.exists(tmp_path) and self.ruta.name not in tmp_path:
                try:
                    os.remove(tmp_path)
                except:
                    pass

if __name__ == "__main__":
    ruta = r"acceso_datos\cache"
    gestor = GestorArchivoJSON(ruta)
    existe = gestor.existe()
    print(f"El archivo existe : {existe}")

