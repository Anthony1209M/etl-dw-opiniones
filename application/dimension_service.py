import time


class DimensionService:
    etapa = "dimensiones"

    def __init__(self, loaders, conectar, logger):
        self.loaders = loaders        # lista de cargadores
        self.conectar = conectar      # función que devuelve una conexión al DW
        self.logger = logger

    def _antes(self, cursor, loader):
        """Gancho: validaciones previas a la carga."""

    def _despues(self, loader, cambios):
        """Gancho: acciones posteriores a la carga."""

    def _cargar(self, loader):
        inicio = time.perf_counter()
        conexion = None
        try:
            conexion = self.conectar()
            cursor = conexion.cursor()
            self._antes(cursor, loader)
            cambios = loader.load(cursor)
            cursor.execute(f"SELECT COUNT(*) FROM {loader.name}")
            total = cursor.fetchone()[0]
            conexion.commit()          # cada tabla es una transacción propia
            segundos = time.perf_counter() - inicio
            self.logger.info(f"[{loader.name}] {cambios} | total en tabla: {total} | {segundos:.2f}s")
            self._despues(loader, cambios)
            return {"tabla": loader.name, "estado": "OK", "cambios": cambios,
                    "total": total, "segundos": segundos}
        except Exception as e:
            if conexion:
                conexion.rollback()    # si falla, no queda la tabla a medias
            self.logger.error(f"[{loader.name}] Falló la carga: {e}", exc_info=True)
            return {"tabla": loader.name, "estado": "ERROR", "cambios": {},
                    "total": 0, "segundos": time.perf_counter() - inicio}
        finally:
            if conexion:
                conexion.close()

    def ejecutar(self):
        self.logger.info(f"Inicio de la carga de {self.etapa}")
        resultados = [self._cargar(loader) for loader in self.loaders]
        self.logger.info(f"Carga de {self.etapa} terminada")
        return resultados