USE DW_Opiniones;
GO

-- 1. Conteo de registros por dimensión
SELECT 'Dim_Cliente' AS Dimension, COUNT(*) AS Registros FROM Dim_Cliente
UNION ALL SELECT 'Dim_Producto', COUNT(*) FROM Dim_Producto
UNION ALL SELECT 'Dim_Fecha', COUNT(*) FROM Dim_Fecha
UNION ALL SELECT 'Dim_Fuente', COUNT(*) FROM Dim_Fuente
UNION ALL SELECT 'Dim_Sentimiento', COUNT(*) FROM Dim_Sentimiento;
GO

-- 2. Cuadre contra el origen (cada par de números debe ser igual)
SELECT (SELECT COUNT(*) FROM analisis_opiniones.dbo.clientes) AS Origen_Clientes,
       (SELECT COUNT(*) FROM Dim_Cliente) AS Dim_Clientes,
       (SELECT COUNT(*) FROM analisis_opiniones.dbo.producto) AS Origen_Productos,
       (SELECT COUNT(*) FROM Dim_Producto) AS Dim_Productos;
GO

-- 3. Búsqueda de duplicados
SELECT IdClienteOrigen, COUNT(*) AS Veces
FROM Dim_Cliente
GROUP BY IdClienteOrigen
HAVING COUNT(*) > 1;

SELECT IdProductoOrigen, COUNT(*) AS Veces
FROM Dim_Producto
GROUP BY IdProductoOrigen
HAVING COUNT(*) > 1;
GO

-- 4. Contenido de cada dimensión
SELECT TOP 10 * FROM Dim_Cliente;
SELECT TOP 10 * FROM Dim_Producto;
SELECT TOP 10 * FROM Dim_Fecha ORDER BY Fecha;
SELECT * FROM Dim_Fuente;
SELECT * FROM Dim_Sentimiento;
GO