
import json
import os
from pathlib import Path

from dotenv import load_dotenv
from pymongo import MongoClient

# Cargar variables del archivo .env
carpeta = Path(__file__).parent
load_dotenv(carpeta / ".env")

# Obtener cadena de conexión
uri = os.environ.get("MONGO_URI")

if not uri:
    raise ValueError("No se encontró MONGO_URI en el archivo .env")

# Conectar con MongoDB Atlas
cliente = MongoClient(uri)
db = cliente["mercabox"]

# Cargar las tres colecciones
for nombre in ["clientes", "productos", "pedidos"]:
    archivo = carpeta / f"{nombre}.json"

    documentos = json.loads(
        archivo.read_text(encoding="utf-8")
    )

    db[nombre].drop()
    db[nombre].insert_many(documentos)

    print(
        f"{nombre}: {db[nombre].count_documents({})} documentos"
    )

print("\nCarga inicial finalizada correctamente.")

cliente.close()
