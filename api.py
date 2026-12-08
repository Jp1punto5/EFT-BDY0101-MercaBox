
"""
API REST de MercaBox
GET /kpis
GET /top-productos

Base de datos: mercabox_analitica
"""

import os
from pathlib import Path

from dotenv import load_dotenv
from flask import Flask, jsonify
from flask_cors import CORS
from pymongo import MongoClient


# ==========================================
# 1. CONFIGURACIÓN
# ==========================================

carpeta = Path(__file__).parent
load_dotenv(carpeta / ".env")

uri = os.environ.get("MONGO_URI")

if not uri:
    raise ValueError("No se encontró MONGO_URI en el archivo .env")

cliente = MongoClient(uri)
db = cliente["mercabox_analitica"]

app = Flask(__name__)
CORS(app)


# ==========================================
# 2. ENDPOINT: KPI
# ==========================================

@app.route("/kpis", methods=["GET"])
def obtener_kpis():

    pipeline = [
        {
            "$group": {
                "_id": None,

                "ventas_totales": {
                    "$sum": {
                        "$cond": [
                            {"$eq": ["$estado", "Completado"]},
                            "$total",
                            0
                        ]
                    }
                },

                "ticket_promedio": {
                    "$avg": {
                        "$cond": [
                            {"$eq": ["$estado", "Completado"]},
                            "$total",
                            None
                        ]
                    }
                },

                "tasa_conversion": {
                    "$avg": {
                        "$multiply": ["$completado", 100]
                    }
                },

                "pedidos_clientes_nuevos": {
                    "$avg": {
                        "$multiply": ["$cliente_nuevo", 100]
                    }
                }
            }
        }
    ]
    
    resultado = list(db.pedidos_limpios.aggregate(pipeline))

    if not resultado:
        return jsonify({"mensaje": "No hay datos disponibles"}), 404

    kpis = resultado[0]
    kpis.pop("_id", None)

    # Redondear indicadores
    for campo in [
        "ventas_totales",
        "ticket_promedio",
        "tasa_conversion",
        "pedidos_clientes_nuevos"
    ]:
        if kpis[campo] is not None:
            kpis[campo] = round(kpis[campo], 2)
    kpis["moneda"] = "CLP"
    return jsonify(kpis)


# ==========================================
# 3. ENDPOINT: TOP 5 PRODUCTOS
# ==========================================

@app.route("/top-productos", methods=["GET"])
def obtener_top_productos():

    pipeline = [
        {
            "$group": {
                "_id": {
                    "producto": "$producto",
                    "categoria": "$categoria"
                },
                "monto_vendido": {
                    "$sum": "$monto"
                },
                "unidades_vendidas": {
                    "$sum": "$cantidad"
                }
            }
        },
        {
            "$sort": {
                "monto_vendido": -1
            }
        },
        {
            "$limit": 5
        },
        {
            "$project": {
                "_id": 0,
                "producto": "$_id.producto",
                "categoria": "$_id.categoria",
                "monto_vendido": 1,
                "unidades_vendidas": 1
            }
        }
    ]

    resultados = list(db.detalle_ventas.aggregate(pipeline))

    return jsonify({
        "moneda": "CLP",
        "productos": resultados
    })


# ==========================================
# 4. INICIAR SERVIDOR
# ==========================================

if __name__ == "__main__":
    try:
        cliente.admin.command("ping")
        print("Conexión con MongoDB Atlas exitosa.")
        print("API MercaBox iniciada.")
        print("KPI: http://127.0.0.1:5000/kpis")
        print("Top productos: http://127.0.0.1:5000/top-productos")

        app.run(
            host="127.0.0.1",
            port=5000,
            debug=True
        )

    finally:
        cliente.close()
