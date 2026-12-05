import re

from domain.interfaces import IFactLoader

_IDENTIFICADOR = re.compile(r"^[A-Za-z0-9_]+$")

# Estos valores deben coincidir con los usados al cargar Dim_Fuente y Dim_Sentimiento
SIN_CLASIFICAR = "Sin clasificar"
SITIO_WEB = "Sitio web"

# Qué columnas usa cada tabla de origen para llenar los hechos
FUENTES = [
    {"tabla": "survey", "id_col": "IdOpinion", "tipo_fuente": "Encuesta",
     "fuente": "LTRIM(RTRIM(o.Fuente))",
     "sentimiento": f"COALESCE(NULLIF(LTRIM(RTRIM(o.Clasificacion)), ''), '{SIN_CLASIFICAR}')",
     "rating": "NULL", "puntaje": "o.PuntajeSatisfaccion"},
    {"tabla": "web_reviews", "id_col": "IdReview", "tipo_fuente": "Reseña web",
     "fuente": f"'{SITIO_WEB}'", "sentimiento": f"'{SIN_CLASIFICAR}'",
     "rating": "o.Rating", "puntaje": "NULL"},
    {"tabla": "social_comments", "id_col": "IdComment", "tipo_fuente": "Red social",
     "fuente": "LTRIM(RTRIM(o.Fuente))", "sentimiento": f"'{SIN_CLASIFICAR}'",
     "rating": "NULL", "puntaje": "NULL"},
]


class FactOpinionesLoader(IFactLoader):
    name = "Fact_Opiniones"

    def __init__(self, source_db):
        # el nombre de la base se inserta en el SQL, por eso se valida
        if not _IDENTIFICADOR.match(source_db):
            raise ValueError(f"Nombre de base de datos inválido: {source_db}")
        self.src = f"{source_db}.dbo"

    def _sql_insert(self, f):
        return f"""
            INSERT INTO Fact_Opiniones
                (IdCliente, IdProducto, IdFecha, IdFuente, IdSentimiento,
                 IdRegistroOrigen, TipoRegistroOrigen, Comentario, Rating, PuntajeSatisfaccion)
            SELECT dc.IdCliente, dp.IdProducto, df.IdFecha, dfu.IdFuente, ds.IdSentimiento,
                   CAST(o.{f['id_col']} AS VARCHAR(100)), '{f['tabla']}',
                   o.Comentario, {f['rating']}, {f['puntaje']}
            FROM {self.src}.{f['tabla']} o
            JOIN Dim_Cliente dc  ON dc.IdClienteOrigen  = CAST(o.IdCliente  AS VARCHAR(50))
            JOIN Dim_Producto dp ON dp.IdProductoOrigen = CAST(o.IdProducto AS VARCHAR(50))
            JOIN Dim_Fecha df    ON df.Fecha = o.Fecha
            JOIN Dim_Fuente dfu  ON dfu.NombreFuente = {f['fuente']}
                                AND dfu.TipoFuente = '{f['tipo_fuente']}'
            JOIN Dim_Sentimiento ds ON ds.Clasificacion = {f['sentimiento']}
            WHERE NOT EXISTS (
                SELECT 1 FROM Fact_Opiniones x
                WHERE x.TipoRegistroOrigen = '{f['tabla']}'
                  AND x.IdRegistroOrigen = CAST(o.{f['id_col']} AS VARCHAR(100))
            )
        """

    def load(self, cursor):
        resultado = {}
        rechazados = 0
        for f in FUENTES:
            # solo entran los registros que aún no están y que encuentran todas sus dimensiones
            cursor.execute(self._sql_insert(f))
            resultado[f["tabla"]] = cursor.rowcount

            # lo que está en el origen y no llegó a los hechos se cuenta como rechazado
            cursor.execute(f"SELECT COUNT(*) FROM {self.src}.{f['tabla']}")
            en_origen = cursor.fetchone()[0]
            cursor.execute("SELECT COUNT(*) FROM Fact_Opiniones WHERE TipoRegistroOrigen = ?",
                           f["tabla"])
            en_hechos = cursor.fetchone()[0]
            rechazados += en_origen - en_hechos
        resultado["rechazados"] = rechazados
        return resultado