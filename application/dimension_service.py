import time


class DimensionService:
    def __init__(self, loaders, conectar, logger):
        self.loaders = loaders        # lista de IDimensionLoader
        self.conectar = conectar      # función que devuelve una conexión al DW
        self.logger = logger

    def _cargar(self, loader):
        inicio = time.perf_counter()
        conexion = self.conectar()
        try:
            cursor = conexion.cursor()
            cambios = loader.load(cursor)
            cursor.execute(f"SELECT COUNT(*) FROM {loader.name}")
            total = cursor.fetchone()[0]
            conexion.commit()          # cada dimensión es una transacción propia
            segundos = time.perf_counter() - inicio
            self.logger.info(f"[{loader.name}] {cambios} | total en tabla: {total} | {segundos:.2f}s")
            return {"dimension": loader.name, "estado": "OK", "cambios": cambios,
                    "total": total, "segundos": segundos}
        except Exception as e:
            conexion.rollback()        # si falla, no queda la dimensión a medias
            self.logger.error(f"[{loader.name}] Falló la carga: {e}", exc_info=True)
            return {"dimension": loader.name, "estado": "ERROR", "cambios": {},
                    "total": 0, "segundos": time.perf_counter() - inicio}
        finally:
            conexion.close()

    def ejecutar(self):
        self.logger.info("Inicio de la carga de dimensiones")
        resultados = [self._cargar(loader) for loader in self.loaders]
        self.logger.info("Carga de dimensiones terminada")
        return resultados