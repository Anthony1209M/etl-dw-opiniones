from infrastructure.dimensions.base import SqlDimensionLoader


class DimFechaLoader(SqlDimensionLoader):
    name = "Dim_Fecha"

    def statements(self):
        s = self.src
        return [("insertados", f"""
            INSERT INTO Dim_Fecha (Fecha, Dia, Mes, Trimestre, Anio)
            SELECT x.f, DAY(x.f), MONTH(x.f), DATEPART(QUARTER, x.f), YEAR(x.f)
            FROM (
                SELECT Fecha AS f FROM {s}.survey WHERE Fecha IS NOT NULL
                UNION
                SELECT Fecha FROM {s}.web_reviews WHERE Fecha IS NOT NULL
                UNION
                SELECT Fecha FROM {s}.social_comments WHERE Fecha IS NOT NULL
            ) x
            WHERE NOT EXISTS (SELECT 1 FROM Dim_Fecha d WHERE d.Fecha = x.f)
            ORDER BY x.f
        """)]


class DimFuenteLoader(SqlDimensionLoader):
    name = "Dim_Fuente"

    def statements(self):
        s = self.src
        return [("insertados", f"""
            INSERT INTO Dim_Fuente (NombreFuente, TipoFuente)
            SELECT x.NombreFuente, x.TipoFuente
            FROM (
                SELECT LTRIM(RTRIM(Fuente)) AS NombreFuente, 'Encuesta' AS TipoFuente
                FROM {s}.survey
                WHERE Fuente IS NOT NULL AND LTRIM(RTRIM(Fuente)) <> ''
                UNION
                SELECT LTRIM(RTRIM(Fuente)), 'Red social'
                FROM {s}.social_comments
                WHERE Fuente IS NOT NULL AND LTRIM(RTRIM(Fuente)) <> ''
                UNION
                SELECT 'Sitio web', 'Reseña web'
                WHERE EXISTS (SELECT 1 FROM {s}.web_reviews)
            ) x
            WHERE NOT EXISTS (
                SELECT 1 FROM Dim_Fuente d
                WHERE d.NombreFuente = x.NombreFuente AND d.TipoFuente = x.TipoFuente
            )
        """)]


class DimSentimientoLoader(SqlDimensionLoader):
    name = "Dim_Sentimiento"

    def statements(self):
        s = self.src
        return [("insertados", f"""
            INSERT INTO Dim_Sentimiento (Clasificacion, Descripcion)
            SELECT x.Clasificacion,
                   CASE WHEN x.Clasificacion = 'Sin clasificar'
                        THEN 'Opinión sin clasificación en el origen (reseñas web y comentarios sociales)'
                        ELSE 'Opinión clasificada como ' + x.Clasificacion END
            FROM (
                SELECT DISTINCT LTRIM(RTRIM(Clasificacion)) AS Clasificacion
                FROM {s}.survey
                WHERE Clasificacion IS NOT NULL AND LTRIM(RTRIM(Clasificacion)) <> ''
                UNION
                SELECT 'Sin clasificar'
            ) x
            WHERE NOT EXISTS (
                SELECT 1 FROM Dim_Sentimiento d WHERE d.Clasificacion = x.Clasificacion
            )
        """)]


class DimClienteLoader(SqlDimensionLoader):
    name = "Dim_Cliente"

    def statements(self):
        s = self.src
        return [
            ("insertados", f"""
                INSERT INTO Dim_Cliente (IdClienteOrigen, Nombre, Email)
                SELECT CAST(c.IdCliente AS VARCHAR(50)), c.Nombre, c.Email
                FROM {s}.clientes c
                WHERE NOT EXISTS (
                    SELECT 1 FROM Dim_Cliente d
                    WHERE d.IdClienteOrigen = CAST(c.IdCliente AS VARCHAR(50))
                )
            """),
            ("actualizados", f"""
                UPDATE d
                SET d.Nombre = c.Nombre, d.Email = c.Email
                FROM Dim_Cliente d
                JOIN {s}.clientes c
                  ON d.IdClienteOrigen = CAST(c.IdCliente AS VARCHAR(50))
                WHERE ISNULL(d.Nombre, '') <> ISNULL(c.Nombre, '')
                   OR ISNULL(d.Email, '')  <> ISNULL(c.Email, '')
            """),
        ]


class DimProductoLoader(SqlDimensionLoader):
    name = "Dim_Producto"

    def statements(self):
        s = self.src
        return [
            ("insertados", f"""
                INSERT INTO Dim_Producto (IdProductoOrigen, Nombre, Categoria)
                SELECT CAST(p.IdProducto AS VARCHAR(50)), p.Nombre, cat.Categoria
                FROM {s}.producto p
                JOIN {s}.categoria cat ON cat.IdCategoria = p.IdCategoria
                WHERE NOT EXISTS (
                    SELECT 1 FROM Dim_Producto d
                    WHERE d.IdProductoOrigen = CAST(p.IdProducto AS VARCHAR(50))
                )
            """),
            ("actualizados", f"""
                UPDATE d
                SET d.Nombre = p.Nombre, d.Categoria = cat.Categoria
                FROM Dim_Producto d
                JOIN {s}.producto p
                  ON d.IdProductoOrigen = CAST(p.IdProducto AS VARCHAR(50))
                JOIN {s}.categoria cat ON cat.IdCategoria = p.IdCategoria
                WHERE ISNULL(d.Nombre, '')    <> ISNULL(p.Nombre, '')
                   OR ISNULL(d.Categoria, '') <> ISNULL(cat.Categoria, '')
            """),
        ]