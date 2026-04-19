import sqlite3

def conectar():
    return sqlite3.connect("misaki_data.db")

def inicializar_db():
    conexion = sqlite3.connect("misaki.db")
    cursor = conexion.cursor()
    # Esto crea la tabla si no está
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS transacciones (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            tipo TEXT,
            nombre TEXT,
            monto REAL,
            fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conexion.commit()
    conexion.close()
    
def agregar_transaccion(tipo, nombre, monto):
    conexion = sqlite3.connect("misaki.db")
    cursor = conexion.cursor()
    # VALUES con S
    cursor.execute("INSERT INTO transacciones (tipo, nombre, monto) VALUES (?, ?, ?)", (tipo, nombre, monto))
    
    # --- SI ESTO NO ESTÁ, EL DATO NO EXISTE ---
    conexion.commit() 
    
    conexion.close()
    print(f"DEBUG: Guardado {tipo} de {monto}") # Pon esto para verlo en consola
    
def obtener_saldo():
    conexion = sqlite3.connect("misaki.db")
    cursor = conexion.cursor()
    cursor.execute("SELECT tipo, monto FROM transacciones")
    transacciones = cursor.fetchall()
    conexion.close()
    
    total = 0.0 # Empezamos en 0.0 para que sea float
    
    if not transacciones:
        return 0.0 # Si no hay nada, devolvemos cero y evitamos el error
        
    for tipo, monto in transacciones:
        # Usamos .lower() por si acaso escribiste "Ingreso" o "Gasto"
        if tipo.lower() == "ingreso":
            total += monto
        else:
            total -= monto
    return total

def obtener_historial():
    conn = sqlite3.connect("misaki.db") # O el nombre de tu base de datos
    cursor = conn.cursor()
    # Asegúrate de que el SELECT no tenga un "WHERE tipo='ingreso'"
    cursor.execute("SELECT tipo, nombre, monto, fecha FROM transacciones ORDER BY id DESC")
    datos = cursor.fetchall()
    conn.close()
    return datos