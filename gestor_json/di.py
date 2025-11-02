# di.py
from __future__ import annotations
from threading import RLock
from typing import Any, Dict, Optional
from .factory import RepositorioFactory
from .metadata import ohlcv_metadata

class Provider:
    """
    🔹 Contenedor central de dependencias (Dependency Injection Provider).
    - Mantiene una única instancia (singleton y thread-safe) de RepositorioFactory.
    - Expone métodos para inicializar, consultar estado y obtener repositorios.
    - Permite resetear el estado para pruebas o reinicializaciones controladas.

    Uso típico:
        Provider.init(base_dir="acceso_datos/cache")
        repo = Provider.repo("BTCUSDT", "1h")
    """

    _lock = RLock()
    _factory: Optional[RepositorioFactory] = None
    _base_dir: Optional[str] = None
    _metadata: Dict[str, Any] = ohlcv_metadata.copy()
    _crear_si_no_existe: bool = True

    def __init__(self) -> None:
        """
        Constructor vacío: esta clase se usa en modo estático (métodos @classmethod).
        Se define para dejar claro el patrón de uso, pero no se instancia normalmente.
        """
        pass

    def __repr__(self) -> str:
        """
        Representación corta del estado del Provider (útil para logs o depuración).
        """
        return (f"Provider(base_dir={self._base_dir!r}, "
                f"initialized={self._factory is not None}, "
                f"crear_si_no_existe={self._crear_si_no_existe})")

    def __str__(self) -> str:
        """
        Cadena legible que resume el estado interno actual.
        """
        return self.__repr__()

    def __copy__(self):
        """
        Evita copias superficiales del Provider.
        """
        raise RuntimeError("Provider es singleton y no se puede copiar.")

    def __deepcopy__(self, memo):
        """
        Evita copias profundas del Provider.
        """
        raise RuntimeError("Provider es singleton y no se puede copiar.")

    # ---------------------------------------------------------
    # 1) Inicialización del Provider
    #    - Configura directorio base y metadatos iniciales.
    #    - Crea la instancia única de RepositorioFactory (singleton).
    #    - Soporta reinicialización forzada (force=True) si ya estaba activo.
    # ---------------------------------------------------------
    @classmethod
    def init(
        cls,
        base_dir: str,
        *,
        metadata: Optional[Dict[str, Any]] = None,
        crear_si_no_existe: bool = True,
        force: bool = False,
    ) -> None:
        """
        Inicializa el Provider con un directorio base y metadatos.

        Args:
            base_dir: Carpeta raíz para los repositorios JSON.
            metadata: Diccionario opcional de metadatos base.
            crear_si_no_existe: Crear archivos automáticamente si no existen.
            force: Forzar reinicialización aunque ya exista una fábrica activa.
        """
        with cls._lock:
            # Si ya hay factory, solo NO reiniciar cuando:
            # - NO se pidió force
            # - Y el base_dir NUEVO es IGUAL al actual
            if cls._factory is not None and not (force or cls._base_dir != base_dir):
                return

            cls._base_dir = base_dir
            cls._metadata = (metadata or ohlcv_metadata).copy()
            cls._crear_si_no_existe = crear_si_no_existe

            cls._factory = RepositorioFactory(
                base_dir=base_dir,
                metadata_base=cls._metadata,
                crear_si_no_existe=crear_si_no_existe,
            )

    # ---------------------------------------------------------
    # 2) Estado del Provider
    #    - Consultar si ya fue inicializado (útil antes de usar factory/repo).
    # ---------------------------------------------------------
    @classmethod
    def is_initialized(cls) -> bool:
        """Devuelve True si el Provider ya fue inicializado."""
        return cls._factory is not None

    # ---------------------------------------------------------
    # 3) Acceso a la fábrica (RepositorioFactory)
    #    - Punto único de acceso a la fábrica para construir repositorios.
    #    - Lanza error claro si se intenta usar sin inicializar.
    # ---------------------------------------------------------
    @classmethod
    def factory(cls) -> RepositorioFactory:
        """
        Retorna la instancia de RepositorioFactory.
        Raises:
            RuntimeError: Si el Provider no fue inicializado antes de llamar.
        """
        if cls._factory is None:
            raise RuntimeError("Provider no inicializado. Llama a Provider.init(base_dir=...).")
        return cls._factory

    # ---------------------------------------------------------
    # 4) Acceso directo a un repositorio por (símbolo, timeframe)
    #    - Azúcar sintáctico sobre factory().repo(...).
    #    - Devuelve un repositorio listo para operar (leer/escribir/metadata).
    # ---------------------------------------------------------
    @classmethod
    def repo(cls, simbolo: str, timeframe: str):
        """
        Devuelve un repositorio específico para el símbolo y timeframe.

        Args:
            simbolo: Par de trading (ej. "BTCUSDT").
            timeframe: Intervalo temporal (ej. "1h", "1d").

        Returns:
            Instancia de RepositorioOHLCV lista para operar.
        """
        return cls.factory().repo(simbolo, timeframe)

    # ---------------------------------------------------------
    # 5) Acceso directo a un repositorio por (símbolo, timeframe)
    #    - Mira dónde está apuntando ahora (cls._base_dir).
    #    - Si ya está apuntando al mismo base_dir, no hace nada.
    #    - Si es diferente (o todavía no estaba inicializado), reinicializa el Provider para esa carpeta.
    # ---------------------------------------------------------
    @classmethod
    def ensure_base(cls, base_dir: str) -> None:
        """Reinicializa si la base actual es distinta (sin necesidad de force explícito)."""
        if cls._base_dir != base_dir or cls._factory is None:
            cls.init(base_dir=base_dir, force=True)

    # ---------------------------------------------------------
    # 6) Reset del Provider
    #    - Restablece el estado a valores por defecto.
    #    - Útil para pruebas unitarias o para reconfigurar el entorno.
    # ---------------------------------------------------------
    @classmethod
    def reset(cls) -> None:
        """
        Reinicia el estado del Provider.
        - Elimina la fábrica activa.
        - Restaura metadatos por defecto.
        - Rehabilita la creación automática de archivos.
        """
        with cls._lock:
            cls._factory = None
            cls._base_dir = None
            cls._metadata = ohlcv_metadata.copy()
            cls._crear_si_no_existe = True
