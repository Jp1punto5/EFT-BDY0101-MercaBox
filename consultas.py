
"""
Consultas de MercaBox - MongoDB Atlas
Q1: Filtro y proyección
Q2: Top 5 productos por unidades vendidas
Q3: Total vendido por mes
Q4: Cantidad de pedidos por región
"""

import os
from pathlib import Path
from pprint import pprint

from dotenv import load_dotenv
from pymongo import MongoClient

# Cargar conexión desde .env
carpeta = Path(__file__).parent
load_dotenv(carpeta / ".env")

uri = os.environ.get("MONGO_URI")

if not uri:
    raise ValueError("No se encontró MONGO_URI en el archivo .env")

cliente = MongoClient(uri)
db = cliente["mercabox"]


# --------------------------------------------------
# Q1: Pedidos completados de un cliente
# Filtro y proyección
# --------------------------------------------------

def consulta_q1():
    print("\n========== Q1: PEDIDOS COMPLETADOS POR CLIENTE ==========")

    cliente_id = input("Ingresa el ID del cliente (ejemplo: cli_22): ").strip()

    resultados = db.pedidos.find(
        {
            "cliente_id": cliente_id,
            "estado": "Completado"
        },
        {
            "_id": 0,
            "fecha": 1,
            "estado": 1
        }
    )

    resultados = list(resultados)

    if resultados:
        pprint(resultados)
    else:
        print("No se encontraron pedidos completados para ese cliente.")


# --------------------------------------------------
# Q2: Top 5 productos por unidades vendidas
# $unwind y $group
# --------------------------------------------------

def consulta_q2():
    print("\n========== Q2: TOP 5 PRODUCTOS MÁS VENDIDOS ==========")

    pipeline = [
        {
            "$match": {
                "estado": "Completado"
            }
        },
        {
            "$unwind": "$items"
        },
        {
            "$group": {
                "_id": "$items.producto_id",
                "unidades_vendidas": {
                    "$sum": "$items.cantidad"
                }
            }
        },
        {
            "$lookup": {
                "from": "productos",
                "localField": "_id",
                "foreignField": "_id",
                "as": "producto"
            }
        },
        {
            "$unwind": "$producto"
        },
        {
            "$project": {
                "_id": 0,
                "producto_id": "$_id",
                "producto": "$producto.nombre",
                "unidades_vendidas": 1
            }
        },
        {
            "$sort": {
                "unidades_vendidas": -1
            }
        },
        {
            "$limit": 5
        }
    ]

    resultados = list(db.pedidos.aggregate(pipeline))
    pprint(resultados)


# --------------------------------------------------
# Q3: Total vendido por mes
# $group
# --------------------------------------------------

def consulta_q3():
    print("\n========== Q3: VENTAS TOTALES POR MES ==========")

    pipeline = [
        {
            "$match": {
                "estado": "Completado"
            }
        },
        {
            "$unwind": "$items"
        },
        {
            "$addFields": {
                "precio_numerico": {
                    "$toDouble": "$items.precio_unitario"
                }
            }
        },
        {
            "$group": {
                "_id": {
                    "$substr": ["$fecha", 0, 7]
                },
                "total_vendido": {
                    "$sum": {
                        "$multiply": [
                            "$items.cantidad",
                            "$precio_numerico"
                        ]
                    }
                }
            }
        },
        {
            "$sort": {
                "_id": 1
            }
        },
        {
            "$project": {
                "_id": 0,
                "mes": "$_id",
                "total_vendido": 1
            }
        }
    ]

    resultados = list(db.pedidos.aggregate(pipeline))
    pprint(resultados)


# --------------------------------------------------
# Q4: Cantidad de pedidos por región
# $lookup
# --------------------------------------------------

def consulta_q4():
    print("\n========== Q4: PEDIDOS POR REGIÓN ==========")

    pipeline = [
        {
            "$lookup": {
                "from": "clientes",
                "localField": "cliente_id",
                "foreignField": "_id",
                "as": "cliente"
            }
        },
        {
            "$unwind": "$cliente"
        },
        {
            "$group": {
                "_id": "$cliente.region",
                "cantidad_pedidos": {
                    "$sum": 1
                }
            }
        },
        {
            "$sort": {
                "cantidad_pedidos": -1
            }
        },
        {
            "$project": {
                "_id": 0,
                "region": "$_id",
                "cantidad_pedidos": 1
            }
        }
    ]

    resultados = list(db.pedidos.aggregate(pipeline))
    pprint(resultados)


# --------------------------------------------------
# EJECUCIÓN DE LAS CUATRO CONSULTAS
# --------------------------------------------------

if __name__ == "__main__":
    try:
        consulta_q1()
        consulta_q2()
        consulta_q3()
        consulta_q4()
    finally:
        cliente.close()
