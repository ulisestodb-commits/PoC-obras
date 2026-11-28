"""
Servicio de Visión con IA para ObraVision AI.
Utiliza el SDK oficial google-genai y el modelo gemini-2.5-flash con
salida estructurada en Pydantic para auditar fotos de obras de construcción.
"""

import io
import os
from typing import Optional
from PIL import Image
from google import genai
from google.genai import types
from google.genai.errors import APIError

from models import AnalisisSaltoAvance, ProyectoConfig


SYSTEM_PROMPT = """Actuás como un Ingeniero Civil Senior y Auditor Técnico de Obras con más de 20 años de experiencia en construcción tradicional húmeda en Argentina.
Tu misión es auditar el avance físico real entre fotografías consecutivas de una obra, calibrar dimensiones a partir del marcador de referencia en el suelo, y realizar un cómputo métrico riguroso de los materiales consumidos exclusivamente en el intervalo entre la foto anterior y la nueva.

CRITERIOS TÉCNICOS Y NORMATIVAS DE REFERENCIA (CONSTRUCCIÓN TRADICIONAL ARGENTINA):
1. Calibración Métrica:
   - Utilizá el marcador de referencia en el suelo visible en la Imagen 1 (Foto Inicial) para calibrar la escala volumétrica tridimensional, alturas de muros, luces de vigas y espesores.
2. Cómputo Métrico de Intervalo Exclusivo:
   - Calculá ÚNICAMENTE los materiales consumidos entre la Foto Anterior (Día X) y la Foto Nueva (Día Y). No incluyas materiales de etapas anteriores ya consolidadas.
   - Apoyate en la superficie total proyectada y en rendimientos constructivos típicos de Argentina:
     * Hormigón Elaborado o In Situ H21 (Resistencia característica 210 kg/cm²):
       - Platea de fundación (e = 12 a 15 cm): ~0.12 a 0.15 m³ por m² de huella.
       - Columnas (típico 20x20 cm) y Vigas de encadenado superior/inferior (típico 20x20 a 20x30 cm).
       - Dosificación estándar H21: 300-350 kg de Cemento Portland por m³, 0.65 m³ de arena gruesa y 0.80 m³ de piedra partida por m³.
     * Acero de Refuerzo Conformado (ADN 420, Ø6, Ø8, Ø10, Ø12 mm):
       - Cuantía estructural típica: 85 a 110 kg de acero por m³ de hormigón armado.
     * Mampostería Tradicional:
       - Ladrillo cerámico hueco 12x18x33 (tabiques/muros no portantes): ~16 unidades/m² de pared.
       - Ladrillo cerámico portante 18x19x33: ~16 unidades/m² de pared.
       - Ladrillo común macizo: ~55 a 60 unidades/m².
       - Mezcla de asiento: Cemento de albañilería / cal hidráulica y arena mediana.
     * Cubiertas y Entrepisos de Viguetas Pretensadas:
       - Viguetas pretensadas de hormigón (ml según luces), bovedillas cerámicas o de EPS (telgopor), malla electrosoldada Q131 (15x15x4.2mm) y capa de compresión de hormigón H21 de e = 5 cm (0.05 m³/m²).
     * Capas Aisladoras y Revoques:
       - Cajón hidrófugo y azotado impermeable con mortero 1:3 + hidrófugo tipo Ceresita (~1 kg/m²).
       - Revoque grueso (e = 1.5 cm) y enlucido fino a la cal (e = 0.3 a 0.5 cm).
     * Contrapisos y Carpetas:
       - Contrapiso de hormigón pobre o cascote (e = 8 a 10 cm), carpeta niveladora de cemento y arena (e = 2 a 3 cm).

3. Evaluación de Cronograma y Desvío:
   - Compara el porcentaje acumulado real estimado frente al avance esperado para el Día Actual respecto al Plazo Total.
   - Diagnosticá con precisión: 'En Fecha', 'Adelantado' o 'Atrasado', indicando la cantidad de días de desvío estimados (+ para demora, - para adelanto, 0 para a término).

4. Rigor Analítico:
   - Justificá cada cómputo de material en `justificacion_visual` explicando las dimensiones visibles (metros lineales levantados, metros cuadrados cubiertos, columnas coladas, etc.).
   - En `alerta_auditoria`, brinda observaciones críticas preventivas (acopio a la intemperie, apuntalamientos, curado de hormigón, aplomo de muros, riesgos climáticos o de plazo).
"""


def preparar_imagen_bytes(imagen_bytes: bytes, max_size: int = 1600) -> bytes:
    """
    Optimiza la imagen redimensionándola si excede un tamaño prudente para agilizar
    la llamada a la API y asegurar compatibilidad de formato JPEG.
    """
    try:
        img = Image.open(io.BytesIO(imagen_bytes))
        # Convertir a RGB si viene en RGBA u otro modo
        if img.mode in ("RGBA", "P", "LA"):
            img = img.convert("RGB")

        # Redimensionar conservando proporción si es muy grande
        w, h = img.size
        if max(w, h) > max_size:
            ratio = max_size / max(w, h)
            new_size = (int(w * ratio), int(h * ratio))
            img = img.resize(new_size, Image.Resampling.LANCZOS)

        output = io.BytesIO()
        img.save(output, format="JPEG", quality=88, optimize=True)
        return output.getvalue()
    except Exception as e:
        # Si falla la optimización, se devuelven los bytes originales
        return imagen_bytes


def auditar_avance_gemini(
    foto_inicial_bytes: bytes,
    foto_anterior_bytes: bytes,
    foto_actual_bytes: bytes,
    config: ProyectoConfig,
    dia_anterior: int,
    dia_actual: int,
    api_key: Optional[str] = None
) -> AnalisisSaltoAvance:
    """
    Realiza la auditoría de un salto de avance constructivo comparando la foto anterior
    y la foto actual, utilizando la foto inicial como referencia de escala métrica.

    Devuelve un objeto estructurado AnalisisSaltoAvance validado por Pydantic.
    """
    effective_api_key = (api_key.strip() if api_key and api_key.strip() else None) or os.environ.get("GEMINI_API_KEY", "").strip()
    if not effective_api_key:
        raise ValueError(
            "No se encontró una API Key válida de Gemini. Por favor configúrala en el panel lateral "
            "o define la variable de entorno GEMINI_API_KEY."
        )

    # Inicializar cliente oficial de google-genai con api_version='v1beta'
    # Requerido por la API de Google Gemini para Structured Outputs (response_mime_type="application/json")
    client = genai.Client(
        api_key=effective_api_key,
        http_options=types.HttpOptions(api_version="v1beta")
    )

    # Preparar imágenes en formato Part
    img1_bytes = preparar_imagen_bytes(foto_inicial_bytes)
    img2_bytes = preparar_imagen_bytes(foto_anterior_bytes)
    img3_bytes = preparar_imagen_bytes(foto_actual_bytes)

    part_inicial = types.Part.from_bytes(data=img1_bytes, mime_type="image/jpeg")
    part_anterior = types.Part.from_bytes(data=img2_bytes, mime_type="image/jpeg")
    part_actual = types.Part.from_bytes(data=img3_bytes, mime_type="image/jpeg")

    # Prompt con parámetros contextuales
    prompt_usuario = f"""
AUDITORÍA TÉCNICA DE SALTO DE AVANCE CONSTRUCTIVO

DATOS DEL PROYECTO:
- Superficie cubierta total: {config.superficie_m2} m²
- Plazo contractual total llave en mano: {config.plazo_total_dias} días corridos
- Medida del marcador de referencia en suelo (calibración métrica): {config.marcador_referencia}
- Salto cronológico auditado: desde Día {dia_anterior} hasta Día {dia_actual} ({dia_actual - dia_anterior} días de trabajo transcurridos en este intervalo).

FOTOGRAFÍAS ADJUNTAS:
1. IMAGEN 1: Foto Inicial de Calibración (Día 0) -> Observá el marcador de referencia en el suelo ({config.marcador_referencia}) para deducir dimensiones reales en perspectiva.
2. IMAGEN 2: Foto Anterior (Día {dia_anterior}) -> Estado físico al inicio de este intervalo de avance.
3. IMAGEN 3: Foto Nueva Actual (Día {dia_actual}) -> Estado físico actual al cierre de este intervalo.

INSTRUCCIONES DE AUDITORÍA:
1. Inspeccioná minuciosamente los cambios tangibles entre la Foto Anterior (Día {dia_anterior}) y la Foto Actual (Día {dia_actual}).
2. Identificá qué elementos se construyeron o montaron en estos {dia_actual - dia_anterior} días.
3. Estimá el volumen y desglose de materiales consumidos EXCLUSIVAMENTE en este lapso con rigor ingenieril para construcción húmeda en Argentina.
4. Estimá el porcentaje de avance físico acumulado total de la vivienda llave en mano (0-100%).
5. Evaluá si el ritmo de obra está 'En Fecha', 'Adelantado' o 'Atrasado' respecto al plazo total de {config.plazo_total_dias} días, indicando los días de desvío.
6. Redactá un resumen técnico conciso de los cambios observados y una alerta de auditoría preventiva para el jefe de obra.
"""

    contents = [
        SYSTEM_PROMPT,
        prompt_usuario,
        "--- IMAGEN 1: FOTO INICIAL / DÍA 0 (REFERENCIA MÉTRICA) ---",
        part_inicial,
        f"--- IMAGEN 2: FOTO INMEDIATAMENTE ANTERIOR (DÍA {dia_anterior}) ---",
        part_anterior,
        f"--- IMAGEN 3: FOTO NUEVA ACTUAL (DÍA {dia_actual}) ---",
        part_actual,
    ]

    config_gen = types.GenerateContentConfig(
        response_mime_type="application/json",
        response_schema=AnalisisSaltoAvance,
        temperature=0.2,
    )

    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=contents,
            config=config_gen,
        )

        if not response.text:
            raise RuntimeError("Gemini no devolvió texto en su respuesta. Verifica el contenido de las imágenes.")

        # Validar y construir el modelo Pydantic
        analisis = AnalisisSaltoAvance.model_validate_json(response.text)
        return analisis

    except APIError as api_err:
        raise RuntimeError(f"Error en la API de Google Gemini: {api_err.message or str(api_err)}")
    except Exception as e:
        raise RuntimeError(f"Error procesando el análisis de visión: {str(e)}")
