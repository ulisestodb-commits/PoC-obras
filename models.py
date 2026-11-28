"""
Modelos de datos y esquemas Pydantic para ObraVision AI.
Define las estructuras para la configuración del proyecto,
la respuesta estructurada de Gemini Vision y el historial de hitos.
"""

from typing import List, Literal, Optional
from pydantic import BaseModel, Field


class MaterialConsumido(BaseModel):
    """Representa un material consumido en un salto de avance constructivo."""
    material: str = Field(
        description="Nombre normalizado del material de construcción tradicional (ej: Hormigón H21, Hierro Nervado Ø8/10/12, Ladrillos Huecos 12x18x33, Cemento Portland, Cal Hidráulica, Arena Gruesa, Piedra Partida, etc.)"
    )
    unidad: str = Field(
        description="Unidad de medida estándar de obra (ej: m³, kg, bolsas 50kg, millares, m², barras de 12m)"
    )
    cantidad_estimada: float = Field(
        description="Cantidad numérica calculada consumida exclusivamente en este intervalo de fotos"
    )
    justificacion_visual: str = Field(
        description="Explicación técnica de la evidencia física visible en la foto que sustenta esta cantidad estimada (dimensiones observadas, m², espesores o volúmenes)"
    )


class AnalisisSaltoAvance(BaseModel):
    """Esquema de salida estructurada generado por Gemini 2.5 Flash."""
    etapa_detectada: str = Field(
        description="Descripción técnica de la labor constructiva ejecutada entre la foto anterior y la actual (ej: 'Hormigonado de platea de fundación y armado de encofrados', 'Levantamiento de mampostería portante hasta altura de dintel', etc.)"
    )
    porcentaje_avance_global: float = Field(
        description="Porcentaje acumulado estimado del avance total de la obra hacia la entrega llave en mano (valor numérico de 0.0 a 100.0)"
    )
    estado_cronograma: Literal["En Fecha", "Adelantado", "Atrasado"] = Field(
        description="Diagnóstico del ritmo de obra comparando el avance real vs el día transcurrido sobre el plazo total"
    )
    dias_desvio: int = Field(
        description="Desvío estimado en días con respecto al cronograma teórico (positivo si está atrasado, negativo si está adelantado, 0 si está en fecha)"
    )
    resumen_tecnico: str = Field(
        description="Descripción analítica concisa de las diferencias físicas tangibles observadas entre la foto anterior y la foto nueva"
    )
    materiales_consumidos: List[MaterialConsumido] = Field(
        description="Lista de materiales consumidos exclusivamente en este intervalo de tiempo analizado"
    )
    alerta_auditoria: str = Field(
        description="Observación técnica de control de calidad, riesgos de ejecución, acopio/protección de materiales o recomendaciones para la dirección de obra"
    )


class ProyectoConfig(BaseModel):
    """Parámetros de configuración del proyecto de construcción."""
    superficie_m2: float = Field(
        default=60.0,
        description="Superficie total cubierta de la obra en metros cuadrados"
    )
    plazo_total_dias: int = Field(
        default=180,
        description="Plazo total estimado para entrega llave en mano en días corridos"
    )
    marcador_referencia: str = Field(
        default="2m x 2m",
        description="Medida física del marcador de referencia en el suelo para calibración métrica"
    )


class HitoObra(BaseModel):
    """Representa un hito/fotografía registrada en el timeline de la obra."""
    id: str = Field(description="Identificador único del hito")
    dia: int = Field(description="Día de obra registrado (0 para calibración inicial, >0 para avances)")
    nombre_archivo: str = Field(description="Nombre del archivo original de la imagen")
    foto_bytes: bytes = Field(description="Bytes binarios de la fotografía")
    es_linea_base: bool = Field(default=False, description="Indica si es la foto inicial de calibración (Día 0)")
    analisis: Optional[AnalisisSaltoAvance] = Field(
        default=None,
        description="Análisis estructurado devuelto por la IA (None en Día 0)"
    )
