# repositorio_json.py
from __future__ import annotations
from typing import Any, List, Dict, Optional
from .gestor_archivo import GestorArchivoJSON


class RepositorioJSON:
    """
    🔹 Repositorio de datos OHLCV basado en archivos JSON.

    Estructura en disco:
        {
          "metadata": {
              "columns": [...],        # nombres de columnas
              "intervalo_ms": ...,     # intervalo en milisegundos
              "last_update": ...,      # última vela registrada
              "total_rows": ...        # número total de filas en 'data'
          },
          "data": [
              [...],  # cada sublista es una fila OHLCV
          ]
        }

    Funcionalidad:
    - Manejo de metadata (lectura, modificación, actualización de total_rows).
    - Inserción, eliminación y consultas sobre filas/columnas.
    - Persistencia mediante GestorArchivoJSON.
    """

    def __init__(
        self,
        gestor_archivo: GestorArchivoJSON,
        metadata_base: Dict[str, Any],
        crear_si_no_existe: bool = True
    ):
        """
        Inicializa un repositorio OHLCV.

        Args:
            gestor_archivo: Gestor de acceso a archivo JSON.
            metadata_base: Metadatos base para inicialización.
            crear_si_no_existe: Si True, crea archivo vacío si no existe.
        """
        self.gestor = gestor_archivo

        # 🔹 Si ya existe archivo → cargarlo y normalizar estructura
        if self.gestor.existe():
            self.contenido: Dict[str, Any] = self._normalizar(
                self.gestor.leer(), metadata_base
            )
        else:
            # 🔹 Si no existe archivo y no está permitido crearlo → error
            if not crear_si_no_existe:
                raise FileNotFoundError(f"No existe: {self.gestor.ruta}")

            # 🔹 Crear estructura inicial en memoria y guardarla
            self.contenido = {"metadata": dict(metadata_base), "data": []}
            self.guardar()

    # =========================================================
    # 1) Utilidad interna: normalización
    #    - Asegura que siempre existan llaves mínimas en metadata
    #      (columns, intervalo_ms, last_update, total_rows).
    # =========================================================
    @staticmethod
    def _normalizar(data: Dict[str, Any], meta_base: Dict[str, Any]) -> Dict[str, Any]:
        """Normaliza un diccionario leído asegurando llaves mínimas en metadata."""
        if not isinstance(data, dict):
            data = {}
        data.setdefault("metadata", {})
        data.setdefault("data", [])
        m = data["metadata"]
        m.setdefault("columns", list(meta_base.get("columns", [])))
        m.setdefault("intervalo_ms", meta_base.get("intervalo_ms"))
        m.setdefault("last_update", meta_base.get("last_update"))
        m.setdefault("total_columns",meta_base.get("total_columns"))
        m.setdefault("total_rows", meta_base.get("total_rows", 0))
        return data

    # =========================================================
    # 2) Metadata
    #    - Lectura y modificación de información auxiliar.
    # =========================================================
    def obtener_metadata(self) -> Dict[str, Any]:
        """Devuelve una copia del metadata."""
        return dict(self.contenido.get("metadata", {}))

    leer_metadata = obtener_metadata  # alias

    def modificar_metadata(self, clave: str, valor: Any) -> None:
        """Modifica un valor específico dentro de metadata."""
        self.contenido["metadata"][clave] = valor

    def actualizar_total_rows(self) -> int:
        """Recalcula y actualiza el total de filas en metadata (basado en longitud de columnas)."""
        data = self.contenido.get("data", [])
        total = len(data[0]) if data else 0
        self.contenido["metadata"]["total_rows"] = total
        return total
    
    def actualizar_total_columns(self) -> int:
        ""
        data = self.contenido.get("data",[])
        total = len(data) if data else 0
        self.contenido["metadata"]["total_columns"]
        return total
    # =========================================================
    # 3) Data (inserción y eliminación)
    # =========================================================

    def agregar_columnas(self, nuevas_cols: List[List[Any]]) -> None:
        """Agrega múltiples columnas (formato columnar) al dataset."""
        if not nuevas_cols:
            return

        if not self.contenido["data"]:
            # primera vez: asignar todas las columnas
            self.contenido["data"] = nuevas_cols
        else:
            # extender cada columna existente
            for i, col in enumerate(nuevas_cols):
                self.contenido["data"][i].extend(col)

        self.guardar()

    def eliminar_por_timestamp(self, timestamp: int, *, auto_guardar: bool = False) -> bool:
        """
        Elimina una fila completa (en formato columnar) cuyo timestamp coincida.
        """
        if not self.contenido["data"]:
            return False

        # columna de timestamps
        tiempos = self.contenido["data"][0]
        try:
            idx = tiempos.index(int(timestamp))
        except ValueError:
            return False

        # eliminar esa fila en TODAS las columnas
        for col in self.contenido["data"]:
            del col[idx]

        if auto_guardar:
            self.guardar()
        return True

    # =========================================================
    # 4) Data (consultas)
    # =========================================================
    def tiene_data(self) -> bool:
        """
        Devuelve True si el repositorio contiene al menos
        una fila en el bloque 'data'.
        """
        data = self.contenido.get("data", [])
        # Verificar que hay columnas y que al menos la primera columna tiene algo
        return bool(data) and len(data[0]) > 0
    
    def obtener_data(self) -> List[List[Any]]:
        """Devuelve todas las columnas completas (copia)."""
        return [list(col) for col in self.contenido.get("data", [])]

    leer_filas = obtener_data
    obtener_filas = obtener_data  # compatibilidad

    def obtener_data_base(self) -> List[List[Any]]:
        """Devuelve las últimas 105 filas en formato columnar."""
        if not self.contenido["data"]:
            return []
        return [col[-105:] for col in self.contenido["data"]]

    def obtener_fila_por_timestamp(self, timestamp: int) -> Optional[List[Any]]:
        """Busca y devuelve una fila (todos los valores de las columnas) por timestamp."""
        if not self.contenido["data"]:
            return None
        tiempos = self.contenido["data"][0]
        try:
            idx = tiempos.index(int(timestamp))
        except ValueError:
            return None
        return [col[idx] for col in self.contenido["data"]]

    def obtener_columna(
        self,
        nombre_columna: str,
        limite: int | None = None,
        *,
        ultimos: int | None = None,
        redondear: int | None = 2,
        strip_strings: bool = True
    ) -> List[float | str | None]:
        """
        Devuelve los valores de una columna específica desde datos en formato columnar.

        Supone que:
        - self.contenido["metadata"]["columns"] es una lista con los nombres de las columnas
        - self.contenido["data"] es una lista de listas en formato columnar:
            [
            [open_time1, open_time2, ...],   # columna 0
            [open1, open2, ...],             # columna 1
            [high1, high2, ...],             # columna 2
            ...
            ]
        """

        columnas = self.contenido.get("metadata", {}).get("columns", [])
        if not columnas:
            raise ValueError("El JSON no contiene 'metadata.columns'.")

        if nombre_columna not in columnas:
            raise ValueError(f"La columna '{nombre_columna}' no existe. Disponibles: {columnas}")

        idx = columnas.index(nombre_columna)

        # 👉 Ahora data[idx] ya es toda la columna
        datos = self.contenido.get("data", [])[idx]

        if ultimos is not None:
            datos = datos[-ultimos:]

        if limite is not None:
            datos = datos[:limite]

        # Procesar cada valor
        out: List[float | str | None] = []
        for valor in datos:
            if isinstance(valor, (int, float)) and redondear is not None:
                valor = round(float(valor), redondear)
            elif isinstance(valor, str) and strip_strings:
                valor = valor.strip()
            out.append(valor)
        return out

    
    def obtener_columna_base(self, nombre_columna: str) -> List[float | str | None]:
        """Devuelve solo los últimos 103 valores de una columna."""
        return self.obtener_columna(nombre_columna, ultimos=105)

    # =========================================================
    # 5) Persistencia
    # =========================================================
    def guardar(self) -> None:
        """Guarda el contenido completo en disco (sobrescribe el archivo JSON)."""
        self.gestor.guardar(self.contenido)
