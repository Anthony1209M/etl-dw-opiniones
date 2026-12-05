import pyodbc

from application.dimension_service import DimensionService
from infrastructure.config_loader import cargar_configuracion
from infrastructure.db_connection import construir_cadena
from infrastructure.dimensions.loaders import (
    DimClienteLoader, DimFechaLoader, DimFuenteLoader,
    DimProductoLoader, DimSentimientoLoader,
)
from infrastructure.logger_service import crear_logger

# Para agregar una dimensión nueva: crear su clase y registrarla aquí
REGISTRO = {
    "Dim_Fecha": DimFechaLoader,
    "Dim_Fuente": DimFuenteLoader,
    "Dim_Sentimiento": DimSentimientoLoader,
    "Dim_Cliente": DimClienteLoader,
    "Dim_Producto": DimProductoLoader,
}


def imprimir_resumen(resultados):
    print("\n===== RESUMEN DE CARGA DE DIMENSIONES =====")
    for r in resultados:
        print(f"{r['dimension']:<16} {r['estado']:<6} {str(r['cambios']):<40} "
              f"total: {r['total']:>5}  {r['segundos']:.2f}s")


def main():
    logger = crear_logger("dw", "logs/carga_dimensiones.log")
    settings = cargar_configuracion()

    loaders = []
    for nombre in settings["dimensions"]:
        if nombre not in REGISTRO:
            raise ValueError(f"Dimensión desconocida: {nombre}")
        loaders.append(REGISTRO[nombre](settings["source_database"]))

    def conectar():
        cadena = construir_cadena(settings["database"], settings["target_database"])
        return pyodbc.connect(cadena)

    resultados = DimensionService(loaders, conectar, logger).ejecutar()
    imprimir_resumen(resultados)


if __name__ == "__main__":
    main()