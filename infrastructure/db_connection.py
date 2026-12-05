def construir_cadena(db, base_datos):
    base = (f"DRIVER={{{db['driver']}}};SERVER={db['server']};"
            f"DATABASE={base_datos};")
    if db.get("user"):
        return base + f"UID={db['user']};PWD={db['password']};"
    return base + "Trusted_Connection=yes;"   # autenticación de Windows