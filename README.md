# 🏗️ ObraVision AI — Auditoría de Obras y Cómputo Métrico con Visión Artificial

Proof of Concept (PoC) web funcional, interactivo y moderno para **auditar el avance de obras de construcción tradicional en Argentina** mediante fotografías secuenciales, estimando el **cómputo métrico de materiales consumidos** en cada salto de avance a través de **Google Gemini 2.5 Flash** con salidas estructuradas estrictas (**Pydantic**).

Repositorio oficial: [ulisestodb-commits/PoC-obras](https://github.com/ulisestodb-commits/PoC-obras)

> 📘 **Documentación Detallada:** Para consultar la justificación técnica ingenieril, dosificaciones y fórmulas matemáticas, revisá el documento [METODO_DE_CALCULO_Y_FUNCIONALIDADES.md](METODO_DE_CALCULO_Y_FUNCIONALIDADES.md).

---

## 🚀 Características Principales

1. **Flujo 100% Dinámico y Agnóstico:**
   - Sin etapas fijas ni fotos hardcodeadas en el código.
   - Todo ocurre en la interfaz web de manera iterativa: Día 0 (Línea base), Foto 1, Foto 2... Foto N.
2. **Calibración Métrica por Marcador en Suelo:**
   - El Día 0 utiliza un marcador de referencia visible en el suelo (ej. `2m x 2m`) para que la IA deduzca alturas, espesores y volúmenes tridimensionales con mayor precisión.
3. **Análisis de Salto Exclusivo con Gemini 2.5 Flash:**
   - En cada nuevo hito se envían a la IA:
     - Foto Inicial (Día 0) como referencia de escala métrica.
     - Foto Inmediatamente Anterior (Día X).
     - Nueva Foto cargada (Día Y).
     - Parámetros del proyecto (superficie en m², plazo total objetivo y días de salto).
   - Estricta salida estructurada (`google-genai` + `Pydantic`):
     - `etapa_detectada`: Labor ejecutada en el intervalo.
     - `porcentaje_avance_global`: Avance acumulado hacia vivienda llave en mano (0-100%).
     - `estado_cronograma`: *En Fecha*, *Adelantado* o *Atrasado*.
     - `dias_desvio`: Días estimados de adelanto o retraso.
     - `resumen_tecnico`: Cambios físicos visibles entre ambas fotos (sin detalles de consumos).
     - `materiales_consumidos`: Lista con material, unidad, cantidad y justificación visual de cómputo basada en rendimientos tradicionales de Argentina (Hormigón H21, hierro conformado ADN 420, ladrillos cerámicos huecos, etc.).
     - `alerta_auditoria`: Observación técnica preventiva de obra.
4. **Dashboard y Visualización de Alto Nivel:**
   - **KPIs Superiores en Vivo:** Avance global con barra de progreso, Día actual vs Plazo contractual, Estado de cronograma y cantidad de hitos auditados.
   - **Curva de Avance con Gadget Reactivo en Hover:** Gráfico interactivo extendido (Curva S real vs teórica) con panel lateral en tiempo real que reacciona instantáneamente (0 ms de latencia) al pasar el cursor sobre los hitos del gráfico, resumiendo el trabajo realizado y cambios sin saturar la vista.
   - **Cómputo Métrico Acumulado:** Tabla consolidada de materiales totales con opción de descarga en CSV.
   - **Línea de Tiempo Visual:** Comparativa de fotos lado a lado (Foto Anterior vs Foto Nueva) con detalle técnico y auditoría por cada hito.

---

## 🛠️ Stack Tecnológico

- **Frontend / Web App:** Python 3 + [Streamlit](https://streamlit.io/) (layout `wide`, componentes visuales y diseño responsive).
- **Inteligencia Artificial / Visión:** Google Gemini API utilizando el SDK oficial **`google-genai`** con el modelo **`gemini-2.5-flash`** y Structured Outputs con **Pydantic v2**.
- **Visualización y Gráficos:** [Plotly](https://plotly.com/python/) y [Pandas](https://pandas.pydata.org/).
- **Procesamiento de Imágenes:** [Pillow (PIL)](https://pillow.readthedocs.io/).
- **Despliegue Cloud:** Listo para [Railway](https://railway.app/) vía `Procfile` y `railway.json`.

---

## 📁 Estructura del Proyecto

```text
PoC-obras/
├── .streamlit/
│   └── config.toml          # Configuración del servidor y paleta de colores de Streamlit
├── app.py                   # Orquestación de la app web y manejo de st.session_state
├── models.py                # Esquemas Pydantic (MaterialConsumido, AnalisisSaltoAvance, etc.)
├── vision_service.py        # Cliente oficial google-genai, prompt de ingeniería civil y Gemini
├── ui_components.py         # KPIs, comparativas visuales, timeline y gráficos Plotly
├── Procfile                 # Comando de arranque para Railway / PaaS
├── railway.json             # Configuración de despliegue en Nixpacks para Railway
├── requirements.txt         # Dependencias Python
├── .gitignore               # Archivos ignorados por Git
├── METODO_DE_CALCULO_Y_FUNCIONALIDADES.md # Manual técnico de fórmulas y métodos ingenieriles
└── README.md                # Documentación del proyecto
```

---

## 💻 Ejecución en Local

### 1. Clonar el Repositorio
```bash
git clone https://github.com/ulisestodb-commits/PoC-obras.git
cd PoC-obras
```

### 2. Crear y Activar Entorno Virtual (Opcional pero recomendado)
```bash
# En Windows (PowerShell):
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# En Linux / macOS:
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Instalar Dependencias
```bash
pip install -r requirements.txt
```

### 4. Configurar la API Key de Gemini
Puedes definir la variable de entorno:
```bash
# Windows (PowerShell):
$env:GEMINI_API_KEY="tu_gemini_api_key_aqui"

# Linux / macOS:
export GEMINI_API_KEY="tu_gemini_api_key_aqui"
```
*(Nota: Si no la defines como variable de entorno, puedes ingresarla directamente en el panel lateral de la aplicación web).*

### 5. Iniciar la Aplicación
```bash
streamlit run app.py
```
La aplicación se abrirá automáticamente en tu navegador en `http://localhost:8501`.

---

## ☁️ Despliegue en Railway (Paso a Paso)

Este repositorio está preparado con `Procfile` y `railway.json` para desplegar con cero configuración adicional en Railway:

1. **Crear Proyecto en Railway:**
   - Ingresá a [railway.app](https://railway.app/) e iniciá sesión con tu cuenta de GitHub.
   - Hacé clic en **"New Project"** ➡️ **"Deploy from GitHub repo"**.
   - Seleccioná el repositorio: `ulisestodb-commits/PoC-obras`.

2. **Configurar Variables de Entorno en Railway:**
   - En el dashboard del servicio en Railway, andá a la pestaña **"Variables"**.
   - Agregá la variable:
     - `GEMINI_API_KEY`: Tu clave de API de Google Gemini (obtenida en [Google AI Studio](https://aistudio.google.com/)).

3. **Verificar Comando de Inicio:**
   - Railway detectará automáticamente el archivo `Procfile` o `railway.json`:
     ```bash
     streamlit run app.py --server.port $PORT --server.address 0.0.0.0
     ```

4. **Generar Dominio Público:**
   - En la pestaña **"Settings"** del servicio, dentro de la sección **"Networking"**, hacé clic en **"Generate Domain"**.
   - ¡Listo! Abrí el dominio generado (ej. `poc-obras-production.up.railway.app`) para usar la plataforma en vivo.

---

## 📋 Flujo de Uso en la Web

1. **Configuración de Proyecto (Sidebar):** Ajustá la superficie en m² (ej. 60 m²), el plazo total (ej. 180 días) y la medida del marcador (ej. `2m x 2m`).
2. **Paso 1 — Calibración (Día 0):** Subí la foto inicial del terreno donde se observe el marcador de suelo y confirmá el Día 0.
3. **Paso 2 — Carga de Avance:** Indicá el día de obra (ej. Día 30, Día 60, Día 95...) y subí la foto correspondiente.
4. **Auditoría con IA:** Hacé clic en **"🚀 Auditar Avance con Gemini 2.5 Flash"**. La IA comparará los cambios respecto al hito anterior, estimará el volumen de materiales según rendimientos de construcción tradicional en Argentina y actualizará el dashboard en tiempo real.
5. **Dashboard & Exportación:** Revisá los gráficos de consumo, la curva de avance acumulado, la galería cronológica y descargá los informes en CSV o JSON.

---

## 📄 Licencia y Créditos
Desarrollado como Proof of Concept para auditoría de obras inteligentes con IA generativa multimodelo.
