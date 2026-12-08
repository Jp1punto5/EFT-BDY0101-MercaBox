# MercaBox – Sistema de análisis de ventas

Proyecto desarrollado para la Evaluación Final Transversal de la asignatura **BDY0101 – Bases de Datos No Relacionales**, Duoc UC.

Solución de análisis de datos comerciales utilizando MongoDB Atlas, Python, PyMongo, Pandas, Flask y Atlas Charts.

## Tecnologías

- Python
- MongoDB Atlas
- PyMongo
- Pandas
- Flask
- Flask-CORS
- python-dotenv
- MongoDB Atlas Charts

## Estructura del proyecto

```text
datos/
├── .env.EXAMPLE
├── .gitignore
├── README.md
├── requirements.txt
├── cargar.py
├── consultas.py
├── crud.py
├── etl.py
├── api.py
├── agregar_pedidos.py
├── clientes.json
├── productos.json
└── pedidos.json
```

## Configuración

1. Clonar el repositorio:

```bash
git clone https://github.com/Jp1punto5/EFT-BDY0101-MercaBox.git
cd EFT-BDY0101-MercaBox/datos
```

2. Instalar las dependencias:

```bash
pip install -r requirements.txt
```

3. Copiar `.env.EXAMPLE` como `.env` y configurar la cadena de conexión de MongoDB Atlas:

```env
MONGO_URI=mongodb+srv://USUARIO:CONTRASEÑA@HOST/
```

Reemplazar los valores de ejemplo por las credenciales propias de MongoDB Atlas.

## Ejecución

Ejecutar los scripts desde la carpeta `datos`:

| Script               | Función                                                                |
|----------------------|------------------------------------------------------------------------|
| `cargar.py`          | Carga los archivos JSON en MongoDB.                                    |
| `consultas.py`       | Ejecuta las cuatro consultas de análisis.                              |
| `crud.py`            | Realiza operaciones de creación, lectura, actualización y eliminación. |
| `etl.py`             | Limpia y transforma los datos en colecciones analíticas.               |
| `api.py`             | Inicia la API Flask.                                                   |
| `agregar_pedidos.py` | Incorpora 10 pedidos para probar la actualización.                     |

**Orden recomendado:** `cargar.py` → `consultas.py` → `crud.py` → `etl.py` → `api.py`.

Para probar la actualización, ejecutar `agregar_pedidos.py` y posteriormente volver a ejecutar `etl.py`.

## API

Con Flask en ejecución, se pueden consultar los siguientes endpoints:

- `GET /kpis`: indicadores principales del negocio.
- `GET /top-productos`: cinco productos con mayor monto vendido.

## Bases de datos

- `mercabox`: datos originales de clientes, productos y pedidos.
- `mercabox_analitica`: información procesada en las colecciones `pedidos_limpios` y `detalle_ventas`.

## Autor

**Juan Pablo Berríos**  
Duoc UC – Ingeniería en Informática  
Evaluación Final Transversal – BDY0101  
2026
