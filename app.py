"""
ObraVision AI — Auditoría Inteligente de Avance de Obras y Cómputo de Materiales
Aplicación principal en Streamlit con Google Gemini 2.5 Flash y Structured Outputs.
"""

import os
import uuid
import streamlit as st

from models import ProyectoConfig, HitoObra
from vision_service import auditar_avance_gemini
from ui_components import (
    aplicar_estilos_css,
    render_header,
    render_kpis,
    render_timeline,
    render_graficos,
    render_materiales_consolidado,
)

# Configuración de página Streamlit (layout wide según especificación)
st.set_page_config(
    page_title="ObraVision AI — Auditoría de Obras",
    page_icon="🏗️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Inyectar estilos CSS profesionales
aplicar_estilos_css()


def inicializar_estado():
    """Inicializa las variables persistentes en st.session_state."""
    if "hitos" not in st.session_state:
        st.session_state.hitos = []
    if "uploader_key_counter" not in st.session_state:
        st.session_state.uploader_key_counter = 0


inicializar_estado()


# ==========================================
# SIDEBAR: CONFIGURACIÓN Y PARÁMETROS
# ==========================================
with st.sidebar:
    st.markdown("### ⚙️ Configuración del Proyecto")
    st.caption("Parámetros generales de la obra tradicional:")

    superficie_m2 = st.number_input(
        "Superficie total cubierta (m²):",
        min_value=10.0,
        max_value=2000.0,
        value=60.0,
        step=5.0,
        help="Superficie proyectada en metros cuadrados para calibrar el volumen global de materiales.",
    )

    plazo_total_dias = st.number_input(
        "Plazo total objetivo (días corridos):",
        min_value=30,
        max_value=1200,
        value=180,
        step=15,
        help="Plazo contractual estimado para la entrega llave en mano.",
    )

    marcador_referencia = st.text_input(
        "Medida del marcador en suelo:",
        value="2m x 2m",
        help="Dimensiones del marco, lona o elemento patrón ubicado en el terreno para calibración métrica.",
    )

    config_actual = ProyectoConfig(
        superficie_m2=superficie_m2,
        plazo_total_dias=plazo_total_dias,
        marcador_referencia=marcador_referencia,
    )

    st.markdown("---")
    st.markdown("### 🔑 Credenciales de IA")

    env_api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    tiene_key_servidor = bool(env_api_key)

    if tiene_key_servidor:
        st.success("🔒 API Key del servidor activa y protegida.", icon="✅")
        api_key_override = st.text_input(
            "Reemplazar con otra API Key (opcional):",
            type="password",
            value="",
            placeholder="Dejar vacío para usar la clave del servidor",
            help="El servidor ya cuenta con una GEMINI_API_KEY configurada en sus variables de entorno de forma segura. Si deseas sobreescribirla temporalmente, ingrésala aquí.",
        )
        effective_api_key = api_key_override.strip() if api_key_override.strip() else env_api_key
    else:
        st.info("ℹ️ No se detectó GEMINI_API_KEY en variables de entorno.", icon="🔑")
        api_key_input = st.text_input(
            "Google Gemini API Key:",
            type="password",
            value="",
            placeholder="Pegá aquí tu clave de Gemini...",
            help="Ingresá la clave obtenida desde Google AI Studio.",
        )
        effective_api_key = api_key_input.strip()

    if effective_api_key:
        st.caption("🟢 Conexión con Gemini 2.5 Flash lista.")
    else:
        st.warning("Se requiere una API Key para auditar fotos.", icon="⚠️")

    st.markdown("---")

    # Botón para reiniciar la sesión / empezar obra nueva
    if st.button("🔄 Reiniciar Sesión / Nueva Obra", use_container_width=True):
        st.session_state.hitos = []
        st.session_state.uploader_key_counter += 1
        st.success("Sesión reiniciada correctamente.")
        st.rerun()

    with st.expander("ℹ️ ¿Cómo funciona este PoC?", expanded=False):
        st.markdown(
            """
            1. **Paso 1:** Cargás la **Foto Inicial (Día 0)** con el marcador de escala en el suelo (ej. `2m x 2m`).
            2. **Paso 2:** Cargás cada **Foto de Avance** indicando el día de obra correspondiente.
            3. **Análisis:** **Gemini 2.5 Flash** compara la foto anterior vs la nueva, calibra la perspectiva con el Día 0 y computa:
               - Etapa ejecutada.
               - % Avance acumulado llave en mano.
               - Estado del cronograma y desvío en días.
               - Cómputo métrico de materiales consumidos en ese intervalo.
               - Alertas preventivas de control técnico.
            """
        )


# ==========================================
# CUERPO PRINCIPAL DE LA APLICACIÓN
# ==========================================
render_header()

hitos = st.session_state.hitos

# ----------------------------------------------------
# CASO 1: AÚN NO SE HA CARGADO LA FOTO INICIAL (DÍA 0)
# ----------------------------------------------------
if len(hitos) == 0:
    st.info(
        "👋 **Bienvenido.** Para comenzar la auditoría, primero debes calibrar el proyecto cargando la **Fotografía Inicial del Terreno (Día 0)**.",
        icon="📌",
    )

    col_info, col_upload = st.columns([1, 1.2])

    with col_info:
        st.markdown("#### 🎯 Calibración de Escala (Día 0)")
        st.markdown(
            f"""
            La foto inicial sirve como ancla métrica tridimensional para todo el ciclo de vida de la obra:
            
            - **Superficie Proyectada:** `{config_actual.superficie_m2} m²`
            - **Plazo Llave en Mano:** `{config_actual.plazo_total_dias} días`
            - **Marcador en Suelo:** `{config_actual.marcador_referencia}`
            
            > **Recomendación:** Asegurate de que en la foto inicial se observe claramente el terreno limpio o excavado y el marcador de referencia en el suelo.
            """
        )

    with col_upload:
        st.markdown("#### 📤 Subir Foto Inicial (Día 0)")
        uploader_key = f"uploader_inicial_{st.session_state.uploader_key_counter}"
        archivo_inicial = st.file_uploader(
            "Selecciona la imagen inicial del terreno (JPG, JPEG o PNG):",
            type=["jpg", "jpeg", "png"],
            key=uploader_key,
        )

        if archivo_inicial is not None:
            st.image(archivo_inicial, caption="Vista previa de Foto Inicial", use_container_width=True)

            if st.button("✅ Confirmar y Establecer Día 0", type="primary", use_container_width=True):
                bytes_inicial = archivo_inicial.getvalue()
                hito_cero = HitoObra(
                    id=f"hito_{uuid.uuid4().hex[:8]}",
                    dia=0,
                    nombre_archivo=archivo_inicial.name,
                    foto_bytes=bytes_inicial,
                    es_linea_base=True,
                    analisis=None,
                )
                st.session_state.hitos.append(hito_cero)
                st.success("¡Foto Inicial (Día 0) registrada exitosamente!")
                st.rerun()

# ----------------------------------------------------
# CASO 2: FOTO INICIAL YA REGISTRADA (BUCLE ITERATIVO)
# ----------------------------------------------------
else:
    # 1. Renderizar KPIs Superiores
    render_kpis(hitos, config_actual)

    # 2. Sección para Cargar Siguiente Foto de Avance
    st.markdown("### 📸 Registrar Siguiente Salto de Avance")
    ultimo_hito = hitos[-1]
    ultimo_dia = ultimo_hito.dia
    siguiente_dia_sugerido = ultimo_dia + 30

    with st.container():
        col_form1, col_form2 = st.columns([1, 1.5])

        with col_form1:
            nuevo_dia = st.number_input(
                "Día de obra de la nueva foto:",
                min_value=ultimo_dia + 1,
                max_value=config_actual.plazo_total_dias * 3,
                value=siguiente_dia_sugerido,
                step=5,
                help=f"Debe ser mayor al día de la foto anterior (Día {ultimo_dia}).",
            )
            st.caption(f"Salto de tiempo: **+{nuevo_dia - ultimo_dia} días** respecto al último hito.")

            archivo_nuevo = st.file_uploader(
                "Subir fotografía del avance (JPG, JPEG o PNG):",
                type=["jpg", "jpeg", "png"],
                key=f"uploader_avance_{len(hitos)}_{st.session_state.uploader_key_counter}",
            )

        with col_form2:
            if archivo_nuevo is not None:
                st.markdown(f"**Comparativa prevista:** Día {ultimo_dia} ➡️ Día {nuevo_dia}")
                col_prev_mini, col_new_mini = st.columns(2)
                with col_prev_mini:
                    st.image(ultimo_hito.foto_bytes, caption=f"Foto Anterior (Día {ultimo_dia})", use_container_width=True)
                with col_new_mini:
                    st.image(archivo_nuevo, caption=f"Nueva Foto (Día {nuevo_dia})", use_container_width=True)

                btn_analizar = st.button(
                    "🚀 Auditar Avance con Gemini 2.5 Flash",
                    type="primary",
                    use_container_width=True,
                )

                if btn_analizar:
                    if not effective_api_key:
                        st.error("⚠️ Falta configurar la GEMINI_API_KEY. Ingresala en el panel lateral para continuar.")
                    else:
                        with st.spinner(f"Auditanado salto (Día {ultimo_dia} ➡️ Día {nuevo_dia}) con Gemini 2.5 Flash..."):
                            try:
                                foto_inicial_bytes = hitos[0].foto_bytes
                                foto_anterior_bytes = ultimo_hito.foto_bytes
                                foto_actual_bytes = archivo_nuevo.getvalue()

                                analisis_resultado = auditar_avance_gemini(
                                    foto_inicial_bytes=foto_inicial_bytes,
                                    foto_anterior_bytes=foto_anterior_bytes,
                                    foto_actual_bytes=foto_actual_bytes,
                                    config=config_actual,
                                    dia_anterior=ultimo_dia,
                                    dia_actual=nuevo_dia,
                                    api_key=effective_api_key,
                                )

                                nuevo_hito = HitoObra(
                                    id=f"hito_{uuid.uuid4().hex[:8]}",
                                    dia=nuevo_dia,
                                    nombre_archivo=archivo_nuevo.name,
                                    foto_bytes=foto_actual_bytes,
                                    es_linea_base=False,
                                    analisis=analisis_resultado,
                                )

                                st.session_state.hitos.append(nuevo_hito)
                                st.success(f"¡Hito del Día {nuevo_dia} analizado exitosamente!")
                                st.rerun()

                            except Exception as err:
                                st.error(f"Error durante la auditoría: {str(err)}")
            else:
                st.info("Subí la siguiente fotografía de obra para habilitar el botón de auditoría con IA.")

    st.markdown("---")

    # 3. Pestañas de Visualización y Dashboard
    tab_dashboard, tab_timeline, tab_proyecto = st.tabs([
        "📊 Dashboard y Gráficos",
        "🗓️ Línea de Tiempo y Comparativas",
        "📋 Parámetros y Exportación"
    ])

    with tab_dashboard:
        render_graficos(hitos, config_actual)
        st.markdown("---")
        render_materiales_consolidado(hitos)

    with tab_timeline:
        render_timeline(hitos)

    with tab_proyecto:
        st.subheader("📋 Resumen de Configuración y Auditoría")
        col_c1, col_c2 = st.columns(2)
        with col_c1:
            st.markdown("##### Parámetros del Proyecto")
            st.write({
                "Superficie cubierta": f"{config_actual.superficie_m2} m²",
                "Plazo contractual total": f"{config_actual.plazo_total_dias} días",
                "Marcador de referencia": config_actual.marcador_referencia,
                "Hitos registrados": len(hitos),
                "Día actual alcanzado": f"Día {ultimo_dia}",
            })
        with col_c2:
            st.markdown("##### Exportar Historial Completo")
            # Exportar datos estructurados en JSON
            historial_exportable = []
            for h in hitos:
                item = {
                    "id": h.id,
                    "dia": h.dia,
                    "es_linea_base": h.es_linea_base,
                    "nombre_archivo": h.nombre_archivo,
                }
                if h.analisis:
                    item["analisis"] = h.analisis.model_dump()
                historial_exportable.append(item)

            import json
            json_str = json.dumps(historial_exportable, indent=2, ensure_ascii=False)
            st.download_button(
                label="📥 Descargar Informe Completo de Auditoría (JSON)",
                data=json_str.encode('utf-8'),
                file_name="auditoria_obra_completa.json",
                mime="application/json",
            )
