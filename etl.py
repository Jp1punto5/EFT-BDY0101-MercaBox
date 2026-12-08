
"""
ETL MercaBox
T1: Eliminar pedidos duplicados.
T2: Normalizar regiones.
T3: Convertir precio_unitario a número.
T4: Convertir fechas y extraer mes.
T5: Desanidar items y cruzar colecciones.
T6: Calcular métricas.

Origen: mercabox
Destino: mercabox_analitica
"""

import os
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv
from pymongo import MongoClient


# ==================================================
# 1. CONEXIÓN A MONGODB ATLAS
# ==================================================

carpeta = Path(__file__).parent
load_dotenv(carpeta / ".env")

uri = os.environ.get("MONGO_URI")

if not uri:
    raise ValueError("No se encontró MONGO_URI en el archivo .env")

cliente = MongoClient(uri)

db_origen = cliente["mercabox"]
db_destino = cliente["mercabox_analitica"]


try:

    # ==================================================
    # 2. EXTRACCIÓN DE DATOS
    # ==================================================

    print("\n========== EXTRACCIÓN DE DATOS ==========")

    df_pedidos = pd.DataFrame(list(db_origen.pedidos.find()))
    df_clientes = pd.DataFrame(list(db_origen.clientes.find()))
    df_productos = pd.DataFrame(list(db_origen.productos.find()))

    pedidos_iniciales = len(df_pedidos)

    print("Pedidos originales:", len(df_pedidos))
    print("Clientes originales:", len(df_clientes))
    print("Productos originales:", len(df_productos))


    # ==================================================
    # T1. ELIMINAR PEDIDOS DUPLICADOS
    # ==================================================

    print("\n========== T1: ELIMINAR DUPLICADOS ==========")

    df_pedidos = df_pedidos.drop_duplicates(
        subset=["cliente_id", "fecha"],
        keep="first"
    ).copy()

    pedidos_limpios_cantidad = len(df_pedidos)
    duplicados_eliminados = pedidos_iniciales - pedidos_limpios_cantidad

    print("Pedidos iniciales:", pedidos_iniciales)
    print("Pedidos duplicados eliminados:", duplicados_eliminados)
    print("Pedidos después de T1:", pedidos_limpios_cantidad)


    # ==================================================
    # T2. NORMALIZAR REGIONES
    # ==================================================

    print("\n========== T2: NORMALIZAR REGIONES ==========")

    df_clientes["region"] = (
        df_clientes["region"]
        .astype(str)
        .str.strip()
        .str.title()
    )

    regiones = sorted(df_clientes["region"].unique())

    print("Regiones encontradas:", regiones)
    print("Cantidad de regiones:", len(regiones))

    if len(regiones) != 7:
        raise ValueError(
            f"Se esperaban 7 regiones, pero se encontraron {len(regiones)}"
        )


    # ==================================================
    # T3. CONVERTIR PRECIO_UNITARIO A NÚMERO
    # ==================================================

    print("\n========== T3: CONVERTIR PRECIOS ==========")

    # Desanidar temporalmente los items para transformar
    # los precios almacenados como texto.

    df_items_temp = df_pedidos[["items"]].explode("items").copy()

    items_normalizados = pd.json_normalize(
        df_items_temp["items"]
    )

    items_normalizados["precio_unitario"] = pd.to_numeric(
        items_normalizados["precio_unitario"],
        errors="coerce"
    )

    if items_normalizados["precio_unitario"].isna().any():
        raise ValueError(
            "Se encontraron precios vacíos o no numéricos."
        )

    print(
        "Precios convertidos correctamente:",
        len(items_normalizados)
    )


    # ==================================================
    # T4. CONVERTIR FECHAS Y EXTRAER MES
    # ==================================================

    print("\n========== T4: CONVERTIR FECHAS ==========")

    df_pedidos["fecha"] = pd.to_datetime(
        df_pedidos["fecha"],
        errors="coerce"
    )

    df_clientes["fecha_registro"] = pd.to_datetime(
        df_clientes["fecha_registro"],
        errors="coerce"
    )

    if df_pedidos["fecha"].isna().any():
        raise ValueError("Existen fechas de pedidos inválidas.")

    if df_clientes["fecha_registro"].isna().any():
        raise ValueError("Existen fechas de registro inválidas.")

    df_pedidos["mes"] = df_pedidos["fecha"].dt.strftime("%Y-%m")

    print("Fechas de pedidos convertidas:", len(df_pedidos))
    print("Meses identificados:", sorted(df_pedidos["mes"].unique()))


    # ==================================================
    # PREPARAR CLIENTES Y PRODUCTOS PARA LOS CRUCES
    # ==================================================

    df_clientes_aux = df_clientes[
        ["_id", "nombre", "region", "fecha_registro"]
    ].rename(
        columns={
            "_id": "cliente_id",
            "nombre": "cliente_nombre"
        }
    )

    df_productos_aux = df_productos[
        ["_id", "nombre", "categoria"]
    ].rename(
        columns={
            "_id": "producto_id",
            "nombre": "producto"
        }
    )


    # ==================================================
    # T6. CALCULAR MÉTRICAS DEL PEDIDO
    # ==================================================

    print("\n========== T6: CALCULAR MÉTRICAS ==========")

    registros_pedidos = []

    for _, pedido in df_pedidos.iterrows():

        cliente_info = df_clientes_aux[
            df_clientes_aux["cliente_id"] == pedido["cliente_id"]
        ]

        if cliente_info.empty:
            raise ValueError(
                f"No se encontró el cliente {pedido['cliente_id']}"
            )

        cliente_info = cliente_info.iloc[0]

        total_pedido = 0

        for item in pedido["items"]:

            precio = pd.to_numeric(
                item["precio_unitario"],
                errors="coerce"
            )

            if pd.isna(precio):
                raise ValueError(
                    f"Precio inválido en pedido {pedido['_id']}"
                )

            total_pedido += item["cantidad"] * float(precio)

        registros_pedidos.append({
            "pedido_id": pedido["_id"],
            "cliente_id": pedido["cliente_id"],
            "cliente_nombre": cliente_info["cliente_nombre"],
            "region": cliente_info["region"],
            "fecha": pedido["fecha"].to_pydatetime(),
            "mes": pedido["mes"],
            "estado": pedido["estado"],
            "campana": pedido["campana"] if pd.notna(pedido["campana"]) else "Sin campaña",
            "total": float(total_pedido),
            "completado": 1 if pedido["estado"] == "Completado" else 0,
            "cliente_nuevo": (
                1 if cliente_info["fecha_registro"].year == 2025 else 0
            )
        })

    df_pedidos_limpios = pd.DataFrame(registros_pedidos)

    print("Pedidos procesados:", len(df_pedidos_limpios))
    print(
        "Pedidos completados:",
        int(df_pedidos_limpios["completado"].sum())
    )
    print(
        "Pedidos de clientes nuevos:",
        int(df_pedidos_limpios["cliente_nuevo"].sum())
    )


    # ==================================================
    # T5. DESANIDAR ITEMS Y CRUZAR COLECCIONES
    # ==================================================

    print("\n========== T5: DESANIDAR ITEMS ==========")

    # Mantener solamente pedidos completados.
    df_completados = df_pedidos[
        df_pedidos["estado"] == "Completado"
    ].copy()

    # Desanidar el arreglo items.
    df_detalle = df_completados.explode("items").copy()

    # Convertir cada item en columnas.
    items = pd.json_normalize(df_detalle["items"])

    df_detalle = df_detalle.drop(columns=["items"]).reset_index(drop=True)

    items = items.reset_index(drop=True)

    df_detalle = pd.concat(
        [df_detalle, items],
        axis=1
    )

    # Convertir precio a número.
    df_detalle["precio_unitario"] = pd.to_numeric(
        df_detalle["precio_unitario"],
        errors="coerce"
    )

    if df_detalle["precio_unitario"].isna().any():
        raise ValueError("Existen precios inválidos en detalle de ventas.")

    # Cruzar con clientes.
    df_detalle = df_detalle.merge(
        df_clientes_aux[["cliente_id", "region"]],
        on="cliente_id",
        how="left",
        validate="many_to_one"
    )

    # Cruzar con productos.
    df_detalle = df_detalle.merge(
        df_productos_aux,
        on="producto_id",
        how="left",
        validate="many_to_one"
    )

    if df_detalle["producto"].isna().any():
        raise ValueError("Hay productos sin correspondencia.")

    if df_detalle["region"].isna().any():
        raise ValueError("Hay clientes sin correspondencia.")

    # Calcular monto por ítem.
    df_detalle["monto"] = (
        df_detalle["cantidad"] *
        df_detalle["precio_unitario"]
    )

    # Seleccionar los campos obligatorios.
    df_detalle_ventas = df_detalle[
        [
            "_id",
            "mes",
            "region",
            "campana",
            "producto",
            "categoria",
            "cantidad",
            "precio_unitario",
            "monto"
        ]
    ].copy()

    df_detalle_ventas = df_detalle_ventas.rename(
        columns={"_id": "pedido_id"}
    )

    df_detalle_ventas["campana"] = (
        df_detalle_ventas["campana"].fillna("Sin campaña")
    )

    print("Registros de detalle generados:", len(df_detalle_ventas))


    # ==================================================
    # 3. CARGA EN MERCAbOX_ANALITICA
    # ==================================================

    print("\n========== CARGA ANALÍTICA ==========")

    # Convertir DataFrames a documentos.
    documentos_pedidos = df_pedidos_limpios.to_dict("records")
    documentos_detalle = df_detalle_ventas.to_dict("records")

    # Reemplazar colecciones para evitar duplicados.
    db_destino.pedidos_limpios.drop()
    db_destino.detalle_ventas.drop()

    if documentos_pedidos:
        db_destino.pedidos_limpios.insert_many(documentos_pedidos)

    if documentos_detalle:
        db_destino.detalle_ventas.insert_many(documentos_detalle)

    print(
        "pedidos_limpios:",
        db_destino.pedidos_limpios.count_documents({})
    )

    print(
        "detalle_ventas:",
        db_destino.detalle_ventas.count_documents({})
    )

    print("\nETL FINALIZADO CORRECTAMENTE.")


finally:
    cliente.close()
