import pyodbc

from application.dimension_service import DimensionService
from application.fact_service import FactService
from infrastructure.config_loader import cargar_configuracion
from infrastructure.db_connection import construir_cadena
from infrastructure.dimensions.loaders import (
    DimClienteLoader, DimFechaLoader, DimFuenteLoader,
    DimProductoLoader, DimSentimientoLoader,
)
from infrastructure.facts.loaders import FactOpinionesLoader
from infrastructure.logger_service import crear_logger

# Para agregar una dimensión nueva: crear su clase y registrarla aquí
REGISTRO_DIMENSIONES = {
    "Dim_Fecha": DimFechaLoader,
    "Dim_Fuente": DimFuenteLoader,
    "Dim_Sentimiento": DimSentimientoLoader,
    "Dim_Cliente": DimClienteLoader,
    "Dim_Producto": DimProductoLoader,
}


def imprimir_resumen(titulo, resultados):
    print(f"\n{titulo}")
    for r in resultados:
        print(f"{r['tabla']:<16} {r['estado']:<6} {str(r['cambios']):<60} "
              f"total: {r['total']:>5}  {r['segundos']:.2f}s")


def main():
    logger = crear_logger("dw", "logs/carga_dw.log")
    settings = cargar_configuracion()

    def conectar():
        cadena = construir_cadena(settings["database"], settings["target_database"])
        return pyodbc.connect(cadena)

    # 1. Dimensiones (los facts dependen de ellas)
    loaders_dim = []
    for nombre in settings["dimensions"]:
        if nombre not in REGISTRO_DIMENSIONES:
            raise ValueError(f"Dimensión desconocida: {nombre}")
        loaders_dim.append(REGISTRO_DIMENSIONES[nombre](settings["source_database"]))

    resultados_dim = DimensionService(loaders_dim, conectar, logger).ejecutar()
    imprimir_resumen("RESUMEN DE CARGA DE DIMENSIONES", resultados_dim)

    if any(r["estado"] != "OK" for r in resultados_dim):
        logger.error("Hubo errores en las dimensiones: no se cargan los facts")
        return

    # 2. Facts
    loaders_fact = [FactOpinionesLoader(settings["source_database"])]
    resultados_fact = FactService(loaders_fact, conectar, logger,
                                  settings["dimensions"]).ejecutar()
    imprimir_resumen("RESUMEN DE CARGA DE FACTS", resultados_fact)


if __name__ == "__main__":
    main()