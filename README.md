# Pila MING — Monitorización Climática en Tiempo Real (Almería)

![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker&logoColor=white)
![MQTT](https://img.shields.io/badge/MQTT-Eclipse%20Mosquitto-3C5280?logo=eclipsemosquitto&logoColor=white)
![Node-RED](https://img.shields.io/badge/ETL-Node--RED-8F0000?logo=nodered&logoColor=white)
![InfluxDB](https://img.shields.io/badge/TSDB-InfluxDB%20v2-22ADF6?logo=influxdb&logoColor=white)
![Grafana](https://img.shields.io/badge/Observabilidad-Grafana-F46800?logo=grafana&logoColor=white)
![Python](https://img.shields.io/badge/Ingesta-Python%203-3776AB?logo=python&logoColor=white)

Pipeline de ingeniería de datos IoT contenerizado con Docker que captura variables meteorológicas de Almería cada 5 minutos desde Open-Meteo, las desacopla vía MQTT, las procesa en Node-RED y las visualiza en Grafana sobre InfluxDB v2.


![Dashboard de Grafana - Monitorización Climática Almería](docs/images/grafana-dashboard.png)

## Qué problema resuelve

Conectar directamente un script de ingesta a una base de datos acopla ambos extremos y complica la tolerancia a fallos.

Este proyecto implementa un pipeline desacoplado y reproducible con la arquitectura MING (Mosquitto, InfluxDB, Node-RED y Grafana) para automatizar todo el ciclo de vida del dato climático de Almería (temperatura, presión y humedad), con gestión de errores y observabilidad en tiempo real.

## Stack utilizado

- **Script de ingesta (Python):** consulta la API pública de Open-Meteo cada 5 minutos con control de errores y publica las lecturas en MQTT.
- **Broker de mensajería (Eclipse Mosquitto):** actúa como bus intermedio entre el recolector y Node-RED para que ambos trabajen de forma independiente.
- **Orquestación ETL (Node-RED):** valida respuestas (HTTP 200), gestiona reintentos y logs de error, y normaliza los payloads hacia la base de datos.
- **Base de datos de series temporales (InfluxDB v2):** almacena e indexa métricas históricas bajo el measurement `almeria_clima`.
- **Visualización y alertas (Grafana):** muestra KPIs actuales, evolución de la última hora, tendencia a 24 h (`↑`/`↓` y `Δ%`) y alertas por variación brusca (`±10%` en 1 h).
- **Infraestructura (Docker Compose):** orquesta los servicios en una red interna aislada con volúmenes persistentes y variables de entorno / secrets.


![Flujo ETL en Node-RED](docs/images/nodered_flow.png) 

## Cómo lanzarlo

### Requisitos previos

- Docker Engine y Docker Compose instalados.
- Conexión a internet con acceso a `api.open-meteo.com`.

### Pasos de despliegue

1. **Clona el repositorio:**
   ```bash
   git clone https://github.com/Moraless13/ming-iot-telemetry-pipeline.git
   cd ming-iot-telemetry-pipeline
   ```
2. **Configura las variables de entorno (sin subir credenciales reales):**
   ```bash
   cp .env_example .env
   ```
   
> [!NOTE]  
> Edita `.env` y tus archivos de configuración/credenciales locales con tus tokens y contraseñas.

3. **Levanta todo el stack en segundo plano:**
   ```bash
   docker compose up -d --build
   ```
4. **Comprueba que los contenedores están activos:**
   ```bash
   docker compose ps
   ```

5. **Accede a los servicios en local:**
   - **Grafana:** `http://localhost:3000` (credenciales definidas en `.env` / por defecto `admin` / `admin`)
   - **InfluxDB v2:** `http://localhost:8086` (`org`, `bucket` y `token` configurados por entorno / secrets)
   - **Node-RED:** `http://localhost:1880` (importa `node-red/flows.json` y pulsa *Deploy* si no carga automáticamente)
   - **Mosquitto:** `mqtt://localhost:1883`

## Decisiones técnicas

- **Desacoplamiento con MQTT antes de escribir en base de datos:** usar Mosquitto como bus intermedio evita pérdidas o bloqueos si la capa de almacenamiento está ocupada y permite añadir futuros suscriptores sin modificar el productor.
- **Modelado de datos en InfluxDB v2 (`almeria_clima`):** se definieron `symbol` (`"T"`, `"P"`, `"H"`) y `source` (`"open-meteo"`) como tags para filtrar rápido en Flux y agrupar por variable o fuente, mientras que `valor` y `cambio_24h` se guardan como fields numéricos para cálculos y agregaciones.
- **Resiliencia y respeto de cadencia:** el productor respeta intervalos estrictos de 5 minutos sin ráfagas y Node-RED incorpora validación explícita de estado HTTP 200, reintentos ante fallos y registro de errores en logs.
- **Seguridad y persistencia:** comunicación entre contenedores por red interna Docker y externalización de credenciales mediante `.env` y variables/archivos de configuración.


![Series temporales en InfluxDB v2](docs/images/influxdb_explorer.png) 

## Variables de entorno principales

| Variable / Secret | Descripción |
| :--- | :--- |
| `INFLUXDB_ORG` / `INFLUXDB_BUCKET` | Organización y bucket destino en InfluxDB v2 (`almeria_clima`). |
| `INFLUXDB_TOKEN` / `INFLUXDB_TOKEN_FILE` | Token de autenticación API v2 para escritura y consulta. |
| `MQTT_BROKER` / `MQTT_PORT` / `MQTT_TOPIC` | Parámetros de conexión y topic en Mosquitto. |
| `GRAFANA_ADMIN_USER` / `GRAFANA_ADMIN_PASSWORD` | Credenciales iniciales de administración en Grafana. |

## Estructura del proyecto

```text
.
├── docs/
│   └── images/
├── grafana/
├── influxdb/
├── influxdb2-config/
├── mosquitto/
│   └── config/
│       └── mosquitto.conf
├── node-red/
│   └── flows.json
├── python/
│   ├── Dockerfile
│   ├── recolector.py
│   └── requirements.txt
├── .env_example
├── .gitignore
├── docker-compose.yml
└── README.md
```

## Autor

- **Isaac Morales** – [GitHub](https://github.com/Moraless13) · [LinkedIn](https://www.linkedin.com/in/isaac-morales-castellón)
