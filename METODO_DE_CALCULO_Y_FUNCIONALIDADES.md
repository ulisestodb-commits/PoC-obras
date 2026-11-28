# 📘 Documentación Técnica: Funcionalidades y Método de Cálculo

## ObraVision AI — Auditoría de Obras y Cómputo Métrico con Visión Artificial

---

## 1. Introducción y Alcance

**ObraVision AI** es un sistema de inspección visual y auditoría técnica diseñado para supervisar el avance físico y el consumo de materiales en obras de **construcción tradicional húmeda en Argentina** (viviendas unifamiliares, desarrollos residenciales y obras civiles de mediana escala).

La plataforma utiliza el modelo multimodal **Google Gemini 2.5 Flash** junto con validación estructurada mediante **Pydantic**, ejecutándose sobre una interfaz web reactiva en **Streamlit**.

A diferencia de los sistemas tradicionales basados en etapas estáticas o nombres de archivos prefijados, ObraVision AI opera con un **enfoque 100% dinámico y agnóstico**: analiza las diferencias volumétricas tangibles entre fotografías consecutivas, calibra la escala espacial mediante un marcador físico de referencia colocado en el terreno, y calcula los materiales consumidos exclusivamente en cada intervalo.

---

## 2. Mapa Funcional del Sistema

### 2.1 Configuración General del Proyecto (Panel Lateral)
Permite parametrizar el contexto físico y contractual de la obra:
- **Superficie total cubierta ($S$ en $\text{m}^2$):** Define la huella y envergadura de la vivienda (default: $60\,\text{m}^2$). Sirve de base para ponderar las cuantías volumétricas globales.
- **Plazo contractual total ($T_{\text{total}}$ en días corridos):** Tiempo objetivo pactado para la entrega llave en mano (default: $180\,\text{días}$).
- **Medida del marcador de suelo ($L_{\text{ref}} \times A_{\text{ref}}$):** Dimensión física del objeto patrón ubicado en el terreno (default: $2\text{m} \times 2\text{m}$).
- **Gestión segura de credenciales (`GEMINI_API_KEY`):** Las claves cargadas en variables de entorno del servidor (e.g. en Railway) permanecen protegidas en el backend y **nunca** se envían al navegador cliente.
- **Reinicio de sesión:** Botón para reiniciar el estado de memoria y auditar una nueva obra desde cero.

---

### 2.2 Paso 1 — Calibración Métrica Inicial (Día 0)
- El usuario ingresa la **Foto Inicial (Día 0)** correspondiente al terreno limpio, nivelado o en fase de excavación inicial.
- **Condición técnica:** En la imagen debe ser visible el marcador patrón en el suelo (ej. marco de madera o lona de $2\text{m} \times 2\text{m}$).
- Esta imagen se almacena en `st.session_state` y se envía como anclaje métrico permanente en todas las auditorías futuras.

---

### 2.3 Paso 2 — Bucle Iterativo de Saltos Constructivos (Día N)
- El sistema habilita la carga del siguiente hito solicitando:
  - **Día de obra:** Número entero ($D_{\text{actual}} > D_{\text{anterior}}$).
  - **Fotografía de avance:** Imagen en formato JPG, JPEG o PNG.
- Al confirmar, el motor envía simultáneamente a Gemini:
  1. **Imagen 1 (Día 0):** Referencia geométrica de calibración.
  2. **Imagen 2 (Día Anterior):** Estado previo de la obra.
  3. **Imagen 3 (Día Actual):** Estado nuevo a evaluar.
  4. **Metadatos del proyecto:** Parámetros de superficie, plazo, dimensión del marcador y días transcurridos.

---

### 2.4 Salida Estructurada con Pydantic (`AnalisisSaltoAvance`)
La respuesta de Gemini se restringe formalmente mediante un esquema JSON validado en Python:
- `etapa_detectada`: Trabajo constructivo realizado en el lapso auditado.
- `porcentaje_avance_global`: Porcentaje acumulado (0 a 100%) hacia la finalización llave en mano.
- `estado_cronograma`: Clasificación categórica estricta (`'En Fecha'`, `'Adelantado'` o `'Atrasado'`).
- `dias_desvio`: Desvío numérico estimado en días respecto al cronograma contractual.
- `resumen_tecnico`: Descripción concisa de los cambios físicos visibles (sin detalles de cómputo).
- `materiales_consumidos`: Lista de objetos con `material`, `unidad`, `cantidad_estimada` y `justificacion_visual`.
- `alerta_auditoria`: Observaciones preventivas de seguridad, acopio o control de calidad.

---

### 2.5 Dashboard y Mando de Control

#### A. Barra de Indicadores Clave (KPIs)
- **Avance Global Acumulado (%):** Porcentaje del último hito auditado acompañado de una barra de progreso visual.
- **Día Actual / Plazo Total:** Indicador del día alcanzado junto con el porcentaje de tiempo contractual consumido.
- **Estado del Cronograma:** Diagnóstico en tiempo real con indicador cromático y delta de desvío en días (+ retraso, - adelanto, a término).
- **Hitos Auditados:** Contador secuencial de fotografías analizadas.

#### B. Curva de Avance con Gadget Reactivo en Hover
- Gráfico extendido que contrasta la **Curva Teórica Contractual** frente al **Avance Real Auditado**.
- **Gadget Lateral Interactivo:** Componente integrado que escucha los eventos `plotly_hover` y `plotly_click`:
  - Al posar el cursor sobre cualquier hito (Día 0, Día 30, Día 45...), el gadget lateral se actualiza instantáneamente (0 ms de latencia) mostrando:
    * Número del Día.
    * Avance realizado / Etapa.
    * Descripción técnica de los cambios.
    * Avance acumulado (%) y estado de cronograma.

#### C. Línea de Tiempo y Comparativas Lado a Lado
- Galería cronológica desplegable en la pestaña *Línea de Tiempo y Comparativas*.
- Presenta las dos fotos del salto (Anterior vs. Nueva) una junto a la otra para verificación visual inmediata.
- Detalla la tabla de materiales consumidos exclusivamente en ese intervalo y la alerta de auditoría emitida por la IA.

#### D. Cómputo Acumulado Total y Exportación
- Consolida y suma las cantidades de todos los materiales utilizados desde el Día 0 hasta la fecha actual.
- Gráfico horizontal de barras que clasifica los insumos por volumen total.
- **Descargas:**
  - Exportación de materiales consolidados en formato **CSV**.
  - Exportación del informe técnico completo en formato **JSON**.

---

## 3. Metodología de Cálculo y Criterios de Ingeniería Civil

El cómputo métrico y la evaluación del avance se rigen por principios de la **ingeniería civil tradicional argentina** (normas CIRSOC e IRAM, y rendimientos estándar de la práctica profesional de obra).

```mermaid
flowchart TD
    A["Foto Inicial (Día 0) + Marcador (2m x 2m)"] --> D["Calibración Métrica Tridimensional"]
    B["Foto Anterior (Día X)"] --> E["Comparativa Diferencial (Delta Físico)"]
    C["Foto Nueva (Día Y)"] --> E
    D --> E
    E --> F["Deducción de Volúmenes y Superficies Nuevas"]
    F --> G["Aplicación de Rendimientos de Construcción Argentina"]
    G --> H["Cómputo Métrico de Materiales del Intervalo"]
    E --> I["Ponderación del Avance Global Acumulado (%)"]
    I --> J["Contraste con Curva S Contractual y Desvío en Días"]
```

---

### 3.1 Calibración Métrica Tridimensional (Factor de Escala $\kappa$)

El marcador de referencia en el suelo (por ejemplo, $2.00\,\text{m} \times 2.00\,\text{m} = 4.00\,\text{m}^2$) actúa como ancla dimensional en la proyección de perspectiva cónica de la cámara.

A partir de la relación entre los píxeles medidos sobre el marcador y sus dimensiones físicas conocidas, el modelo establece una función de transferencia métrica para estimar longitudes lineales ($L$), alturas de paramento ($H$), espesores ($e$) y superficies cubiertas ($A$):

$$\kappa = \frac{L_{\text{real}}}{L_{\text{pixel}}}$$

Con esta calibración, cualquier elemento físico construido en el intervalo (muro levantado, columna colada o platea hormigonada) se dimensiona a escala métrica real.

---

### 3.2 Rendimientos Constructivos de Referencia (Construcción Húmeda Argentina)

#### 1. Hormigón Estructural H21 (Resistencia característica $f'c \ge 210\,\text{kg/cm}^2$)
Utilizado en fundaciones (plateas, zapatas corridas, pilotines), columnas, vigas de encadenado y losas.
- **Plateas de Fundación:**
  - Espesor típico: $e = 0.12\,\text{m}$ a $0.15\,\text{m}$.
  - Volumen: $V_{\text{platea}} = S_{\text{huella}} \times e$ (para $60\,\text{m}^2 \times 0.15\,\text{m} \approx 9.00\,\text{m}^3$).
- **Vigas de Encadenado y Columnas:**
  - Secciones típicas: $0.20\,\text{m} \times 0.20\,\text{m}$ o $0.20\,\text{m} \times 0.30\,\text{m}$.
- **Dosificación Estándar por cada metro cúbico ($\text{m}^3$) de Hormigón H21:**
  * **Cemento Portland:** $300$ a $350\,\text{kg}$ (equivalente a $6$ a $7$ bolsas de $50\,\text{kg}$).
  * **Arena gruesa:** $0.65\,\text{m}^3$.
  * **Piedra partida (granito o canto rodado):** $0.80\,\text{m}^3$.
  * **Agua de mezclado:** $180$ a $200\,\text{litros}$.

#### 2. Acero de Refuerzo Estructural (ADN 420 / Hierro Nervado Conformado)
- **Cuantías promedio en edificación tradicional:**
  * Platea de fundación con doble malla y refuerzos: $80$ a $95\,\text{kg}$ de acero por $\text{m}^3$ de hormigón.
  * Columnas y vigas de encadenado portantes: $90$ a $115\,\text{kg}$ de acero por $\text{m}^3$ de hormigón.
  * Diámetros empleados: barras longitudinales $\varnothing 8\,\text{mm}$, $\varnothing 10\,\text{mm}$ y $\varnothing 12\,\text{mm}$; estribos de confinamiento $\varnothing 6\,\text{mm}$ espaciados cada $15$ a $20\,\text{cm}$.

#### 3. Mampostería Tradicional y Morteros de Asiento
- **Ladrillo Cerámico Hueco $12 \times 18 \times 33\,\text{cm}$ (tabiques divisorios y muros de cerramiento):**
  - Consumo unitario: $\approx 16\,\text{unidades}/\text{m}^2$ de muro.
  - Mortero de asiento (cemento de albañilería / cal hidráulica + arena): $\approx 0.020\,\text{m}^3/\text{m}^2$.
- **Ladrillo Cerámico Portante $18 \times 19 \times 33\,\text{cm}$ (muros de carga):**
  - Consumo unitario: $\approx 16\,\text{unidades}/\text{m}^2$ de muro.
  - Mortero de asiento: $\approx 0.035\,\text{m}^3/\text{m}^2$.
- **Ladrillo Común Macizo ($5.5 \times 12 \times 26\,\text{cm}$):**
  - Consumo unitario en pared de $15\,\text{cm}$: $\approx 55$ a $60\,\text{unidades}/\text{m}^2$.
  - En pared de $30\,\text{cm}$: $\approx 110$ a $120\,\text{unidades}/\text{m}^2$.

#### 4. Cubiertas y Entrepisos de Viguetas Pretensadas
- **Viguetas de hormigón pretensado:** Distribución modulada a intereje de $50\,\text{cm}$ ($2\,\text{ml}$ de vigueta por $\text{m}^2$ de losa).
- **Bovedillas cerámicas o de EPS (poliestireno expandido / telgopor):** $\approx 5\,\text{bloques}/\text{m}^2$.
- **Malla de repartición electrosoldada:** Malla Q131 ($\varnothing 4.2\,\text{mm}$ en cuadrícula $15 \times 15\,\text{cm}$).
- **Capa de compresión de hormigón H21:** Espesor $e = 5\,\text{cm}$ ($0.05\,\text{m}^3/\text{m}^2$).

#### 5. Capas Aisladoras, Revoques y Terminaciones Húmedas
- **Cajón Hidrófugo y Azotado Impermeable:**
  - Mortero 1:3 (cemento y arena fina/mediana) aditivado con hidrófugo inorgánico tipo Ceresita a razón de $1\,\text{kg}/\text{m}^2$.
- **Revoque Grueso (Jaharro):**
  - Espesor nominal: $1.5\,\text{cm}$ a $2.0\,\text{cm}$.
  - Dosificación: Mortero aéreo/hidráulico (cal hidráulica, cemento, arena gruesa), consumo de mortero $\approx 0.020\,\text{m}^3/\text{m}^2$.
- **Revoque Fino (Enlucido a la cal):**
  - Espesor nominal: $0.3\,\text{cm}$ a $0.5\,\text{cm}$.
  - Dosificación: Cal aérea hidratada + arena tamizada fina, consumo $\approx 0.005\,\text{m}^3/\text{m}^2$.
- **Contrapiso y Carpeta de Nivelación:**
  - Contrapiso de cascote o arcilla expandida ($e = 8$ a $10\,\text{cm}$): $\approx 0.09\,\text{m}^3/\text{m}^3$.
  - Carpeta hidrófuga/niveladora ($e = 2$ a $2.5\,\text{cm}$): mortero $1:3$ cemento y arena ($\approx 0.025\,\text{m}^3/\text{m}^2$).

---

### 3.3 Estimación del Avance Físico Global Acumulado ($P_{\text{global}}$)

El avance físico hacia la vivienda llave en mano se evalúa integrando el peso relativo ponderado que cada rubro representa sobre el costo y esfuerzo total de una obra tradicional típica:

| Rubro Constructivo Principal | Ponderación Típica sobre Llave en Mano ($w_i$) |
| :--- | :---: |
| 1. Trabajos Preliminares, Replanteo y Movimiento de Suelos | $3\% - 5\%$ |
| 2. Estructura Resistente y Cimientos (Platea, Vigas, Columnas) | $18\% - 22\%$ |
| 3. Mampostería (Muros Exteriores, Portantes e Interiores) | $16\% - 20\%$ |
| 4. Cubierta de Techo y Losa de Compresión | $12\% - 15\%$ |
| 5. Instalaciones Embutidas (Sanitaria, Gas, Electricidad) | $10\% - 12\%$ |
| 6. Aislaciones, Revoques (Grueso y Fino) y Contrapisos | $12\% - 15\%$ |
| 7. Pisos, Revestimientos y Cielorrasos | $8\% - 10\%$ |
| 8. Carpinterías, Pintura, Artefactos y Terminaciones Finales | $8\% - 10\%$ |

El avance global resultante $P_{\text{global}}$ se calcula mediante la sumatoria del avance de cada rubro observable:

$$P_{\text{global}} = \sum_{i=1}^{n} w_i \times p_i$$

Donde $w_i$ es la ponderación del rubro $i$ y $p_i \in [0, 1]$ es el grado de completitud física evidenciado en la fotografía.

---

### 3.4 Diagnóstico de Cronograma y Cálculo de Desvío en Días

El progreso contractual esperado para un día transcurrido $D_{\text{actual}}$ dentro del plazo total $T_{\text{total}}$ se modela mediante la curva de avance teórica acumulada $P_{\text{teorico}}(D)$.

Para un cronograma lineal de referencia:

$$P_{\text{teorico}}(D_{\text{actual}}) = \left( \frac{D_{\text{actual}}}{T_{\text{total}}} \right) \times 100$$

El desvío en porcentaje ($\Delta P$) se define como:

$$\Delta P = P_{\text{global}} - P_{\text{teorico}}(D_{\text{actual}})$$

A partir de $\Delta P$, el modelo calcula el **desvío en días corridos** ($\delta_{\text{dias}}$):

$$\delta_{\text{dias}} = \text{round}\left( \frac{P_{\text{teorico}}(D_{\text{actual}}) - P_{\text{global}}}{100} \times T_{\text{total}} \right)$$

#### Criterio de Clasificación:
- **`'En Fecha'`:** Si $|\delta_{\text{dias}}| \le 3\,\text{días}$ (el ritmo de avance coincide con la planificación técnica dentro del margen de tolerancia).
- **`'Adelantado'`:** Si $\delta_{\text{dias}} < -3\,\text{días}$ (el avance real supera el porcentaje programado para esa fecha).
- **`'Atrasado'`:** Si $\delta_{\text{dias}} > 3\,\text{días}$ (el avance real se encuentra por debajo del umbral contractual requerido, requiriendo reprogramación o aceleración).

---

## 4. Trazabilidad, Seguridad y Buenas Prácticas

1. **Aislamiento de Credenciales:** La variable `GEMINI_API_KEY` reside en el entorno de ejecución (`os.environ`). La aplicación nunca transmite ni almacena claves en la sesión del cliente web.
2. **Inmutabilidad de Datos Auditados:** Cada hito queda registrado en `st.session_state` con identificador único UUID, sello de día cronológico, bytes de imagen y metadatos de análisis.
3. **Cero Suposiciones Hardcodeadas:** Ninguna etapa de obra está fija en el código fuente. La IA deduce dinámicamente el avance de acuerdo con lo que observa entre la foto previa y la actual, haciéndola aplicable a cualquier secuencia constructiva real.
