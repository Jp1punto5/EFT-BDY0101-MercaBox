
"""
Operaciones CRUD de MercaBox
Create, Read, Update, Delete
"""

import os
from pathlib import Path
from dotenv import load_dotenv
from pymongo import MongoClient
from pprint import pprint

# Conexión
carpeta = Path(__file__).parent
load_dotenv(carpeta / ".env")

uri = os.environ.get("MONGO_URI")

if not uri:
    raise ValueError("No se encontró MONGO_URI en el archivo .env")

cliente = MongoClient(uri)
db = cliente["mercabox"]


try:
    # --------------------------------
    # CREATE: Crear un cliente
    # --------------------------------
    print("\n========== CREATE ==========")

    nuevo_cliente = {
        "_id": "cli_prueba_crud",
        "nombre": "Cliente Prueba CRUD",
        "email": "prueba.crud@mercabox.cl",
        "region": "Metropolitana",
        "fecha_registro": "2025-06-30T12:00:00"
    }

    db.clientes.replace_one(
        {"_id": nuevo_cliente["_id"]},
        nuevo_cliente,
        upsert=True
    )

    print("Cliente creado:")
    pprint(db.clientes.find_one({"_id": "cli_prueba_crud"}))


    # --------------------------------
    # READ: Consultar el cliente
    # --------------------------------
    print("\n========== READ ==========")

    cliente_encontrado = db.clientes.find_one(
        {"_id": "cli_prueba_crud"}
    )

    pprint(cliente_encontrado)


    # --------------------------------
    # UPDATE: Actualizar precio
    # --------------------------------
    print("\n========== UPDATE ==========")

    producto_id = "prod_1"

    producto_original = db.productos.find_one(
        {"_id": producto_id}
    )

    if producto_original:
        precio_original = producto_original["precio"]

        resultado = db.productos.update_one(
            {"_id": producto_id},
            {"$set": {"precio": 45000}}
        )

        print("Documentos modificados:", resultado.modified_count)
        print("Producto actualizado:")
        pprint(db.productos.find_one({"_id": producto_id}))

        # Restaurar precio original para no alterar los datos
        db.productos.update_one(
            {"_id": producto_id},
            {"$set": {"precio": precio_original}}
        )

        print("Precio original restaurado:", precio_original)

    else:
        print("No se encontró el producto.")


    # --------------------------------
    # DELETE: Eliminar cliente de prueba
    # --------------------------------
    print("\n========== DELETE ==========")

    resultado = db.clientes.delete_one(
        {"_id": "cli_prueba_crud"}
    )

    print("Clientes eliminados:", resultado.deleted_count)

    verificacion = db.clientes.find_one(
        {"_id": "cli_prueba_crud"}
    )

    print("Cliente después de eliminar:", verificacion)

finally:
    cliente.close()
