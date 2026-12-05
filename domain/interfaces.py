from abc import ABC, abstractmethod


class IDimensionLoader(ABC):
    """Contrato que debe cumplir la carga de cualquier dimensión."""
    name: str    # nombre de la tabla en el almacén de datos

    @abstractmethod
    def load(self, cursor) -> dict:
        """Carga la dimensión y devuelve cuántos registros insertó y actualizó."""