from application.dimension_service import DimensionService


class FactService(DimensionService):
    """Igual que el servicio de dimensiones, pero exige que las dimensiones estén cargadas."""
    etapa = "facts"

    def __init__(self, loaders, conectar, logger, dimensiones_requeridas):
        super().__init__(loaders, conectar, logger)
        self.requeridas = dimensiones_requeridas

    def _antes(self, cursor, loader):
        for tabla in self.requeridas:
            cursor.execute(f"SELECT COUNT(*) FROM {tabla}")
            if cursor.fetchone()[0] == 0:
                raise ValueError(f"{tabla} está vacía: carga primero las dimensiones")

    def _despues(self, loader, cambios):
        if cambios.get("rechazados"):
            self.logger.warning(
                f"[{loader.name}] {cambios['rechazados']} registros del origen no se cargaron "
                f"(falta fecha o no hay coincidencia en alguna dimensión)")