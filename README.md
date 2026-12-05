# Carga de dimensiones del almacén de datos

Carga de las dimensiones de `DW_Opiniones` desde la base transaccional `analisis_opiniones`, del proyecto Sistema de Análisis de Opiniones de Clientes. Hecho en Python con una arquitectura por capas (domain, application, infrastructure).

## Qué hace

Carga las cinco dimensiones: `Dim_Cliente`, `Dim_Producto`, `Dim_Fecha`, `Dim_Fuente` y `Dim_Sentimiento` y carga Fact_Opiniones solo con los registros nuevos. Cada una se carga en su propia transacción y solo se insertan los registros que no existen todavía, por lo que se puede ejecutar varias veces sin duplicar datos. `Dim_Cliente` y `Dim_Producto` también actualizan los datos que cambien en el origen.

## Requisitos

- Python 3.10 o superior
- SQL Server con las bases `analisis_opiniones` y `DW_Opiniones` en la misma instancia
- ODBC Driver 17 for SQL Server

## Instalación

```
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```

Si dejas `DB_USER` y `DB_PASSWORD` vacíos en el `.env`, se usa la autenticación de Windows.

## Ejecución

```
python main.py
```

Al terminar se muestra un resumen con los registros insertados, actualizados y el total de cada dimensión. El detalle queda en `logs/carga_dimensiones.log`.

El archivo `logs/carga_dw.log` se crea o se agrega en cada ejecución. Registra el inicio y el fin de la carga de dimensiones y de facts, el resultado de cada tabla (insertados, actualizados, rechazados, total y tiempo) y los errores con su traza.

## Verificación

Las consultas de `verificacion.sql` permiten comprobar el resultado en SSMS.

## Estructura

```
├── main.py              # Punto de entrada
├── settings.json        # Bases de datos y dimensiones a cargar
├── domain/              # Interfaz IDimensionLoader
├── application/         # Servicio que ejecuta las cargas
└── infrastructure/      # Cargadores por dimensión, conexión, logger y configuración
```