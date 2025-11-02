# factory.py
from pathlib import Path
from typing import Any, Dict, Optional
from .gestor_archivo import GestorArchivoJSON
from .gestor_archivo_dummy import GestorArchivoJSONDummy
from .repositorio_json import RepositorioJSON
from .metadata import ohlcv_metadata
from .config import USE_DISK

class RepositorioFactory:
    """
    Fábrica de repositorios y gestores de archivos OHLCV.

    - Centraliza la creación de instancias de RepositorioJSON.
    - Configura el directorio base y metadatos comunes.
    - Permite obtener repositorios listos para leer/escribir datos.

    Uso típico:
        factory = RepositorioFactory(base_dir="acceso_datos/cache")
        repo = factory.repo("BTCUSDT", "1h")
        datos = repo.leer_todo()
    """

    def __init__(
        self,
        base_dir: str,
        metadata_base: Optional[Dict[str, Any]] = None,
        crear_si_no_existe: bool = True,
    ):
        """
        Inicializa la fábrica.

        Args:
            base_dir: Carpeta raíz para los archivos JSON.
            metadata_base: Diccionario de metadatos base para los repositorios.
            crear_si_no_existe: Indica si crear archivos automáticamente al inicializar.
        """
        self.base_dir = Path(base_dir)
        self.metadata_base = (metadata_base or ohlcv_metadata).copy()
        self.crear_si_no_existe = crear_si_no_existe
    # ---------------------------------------
    # Método principal: creación de repositorios
    # ---------------------------------------
    def repo(self, simbolo: str, timeframe: str) -> RepositorioJSON:
        """
        Devuelve un repositorio OHLCV configurado para un símbolo y timeframe.

        Args:
            simbolo: Par de trading (ej. "BTCUSDT").
            timeframe: Intervalo temporal (ej. "1h", "1d").

        Returns:
            RepositorioJSON: Objeto repositorio listo para operar.
        """
        ruta = self.base_dir / simbolo / f"{timeframe}.json"
        gestor = self._gestor_cls()(ruta)
        return RepositorioJSON(
            gestor_archivo=gestor,
            metadata_base=self.metadata_base,
            crear_si_no_existe=self.crear_si_no_existe,
        )

    # ---------------------------------------
    # Método alternativo: gestor directo
    # ---------------------------------------
    def gestor(self, simbolo: str, timeframe: str) -> GestorArchivoJSON:
        """
        Devuelve un gestor de archivo JSON sin pasar por el repositorio.

        Args:
            simbolo: Par de trading.
            timeframe: Intervalo temporal.

        Returns:
            GestorArchivoJSON: Objeto gestor de bajo nivel.
        """
        ruta = self.base_dir / simbolo / f"{timeframe}.json"
        return self._gestor_cls()(ruta)
    
    def _gestor_cls(self):   # 👈 CAMBIO 3: método auxiliar para decidir la clase
        return GestorArchivoJSON if USE_DISK else GestorArchivoJSONDummy


