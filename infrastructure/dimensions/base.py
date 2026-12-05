import re

from domain.interfaces import IDimensionLoader

_IDENTIFICADOR = re.compile(r"^[A-Za-z0-9_]+$")


class SqlDimensionLoader(IDimensionLoader):
    """Base común: cada dimensión solo define sus sentencias SQL."""

    def __init__(self, source_db):
        # el nombre de la base se inserta en el SQL, por eso se valida
        if not _IDENTIFICADOR.match(source_db):
            raise ValueError(f"Nombre de base de datos inválido: {source_db}")
        self.src = f"{source_db}.dbo"

    def statements(self) -> list[tuple[str, str]]:
        """Lista de (etiqueta, sql). Ejemplo: ('insertados', 'INSERT ...')."""
        raise NotImplementedError

    def load(self, cursor):
        resultado = {}
        for etiqueta, sql in self.statements():
            cursor.execute(sql)
            resultado[etiqueta] = cursor.rowcount
        return resultado