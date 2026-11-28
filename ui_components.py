"""
Componentes de Interfaz de Usuario y Gráficos Interactivos para ObraVision AI.
Incluye renderizado de KPIs, galería/timeline cronológico, y gráficos Plotly
para consumo de materiales y curva de avance de obra.
"""

from typing import List, Dict, Any
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from models import HitoObra, ProyectoConfig


def aplicar_estilos_css():
    """Inyecta CSS personalizado para un aspecto moderno, limpio y profesional."""
    st.markdown(
        """
        <style>
        /* Tipografía y espaciado general */
        .main-header {
            font-size: 2.2rem;
            font-weight: 700;
            color: #1E293B;
            margin-bottom: 0.2rem;
            display: flex;
            align-items: center;
            gap: 12px;
        }
        .sub-header {
            font-size: 1.05rem;
            color: #64748B;
            margin-bottom: 1.5rem;
        }
        .badge-poc {
            background: linear-gradient(135deg, #0284C7 0%, #0369A1 100%);
            color: white;
            font-size: 0.75rem;
            padding: 4px 10px;
            border-radius: 9999px;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.05em;
        }

        /* Tarjetas de KPIs */
        .kpi-container {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(210px, 1fr));
            gap: 16px;
            margin-bottom: 1.8rem;
        }
        .kpi-card {
            background-color: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-radius: 12px;
            padding: 16px 20px;
            box-shadow: 0 1px 3px rgba(0, 0, 0, 0.05);
            transition: transform 0.15s ease, box-shadow 0.15s ease;
        }
        .kpi-card:hover {
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
        }
        .kpi-title {
            font-size: 0.82rem;
            color: #64748B;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.03em;
            margin-bottom: 4px;
        }
        .kpi-value {
            font-size: 1.85rem;
            font-weight: 700;
            color: #0F172A;
            line-height: 1.2;
        }
        .kpi-subtext {
            font-size: 0.8rem;
            margin-top: 6px;
            font-weight: 500;
        }

        /* Badges de estado */
        .status-badge {
            display: inline-block;
            padding: 4px 10px;
            border-radius: 6px;
            font-size: 0.78rem;
            font-weight: 600;
        }
        .status-en-fecha {
            background-color: #DCFCE7;
            color: #166534;
            border: 1px solid #86EFAC;
        }
        .status-adelantado {
            background-color: #E0F2FE;
            color: #0369A1;
            border: 1px solid #7DD3FC;
        }
        .status-atrasado {
            background-color: #FEE2E2;
            color: #991B1B;
            border: 1px solid #FCA5A5;
        }

        /* Tarjeta de hito en timeline */
        .timeline-card {
            background-color: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-radius: 12px;
            padding: 20px;
            margin-bottom: 24px;
            box-shadow: 0 2px 6px rgba(0, 0, 0, 0.04);
        }
        .timeline-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            border-bottom: 1px solid #F1F5F9;
            padding-bottom: 12px;
            margin-bottom: 16px;
        }
        .timeline-day {
            font-size: 1.25rem;
            font-weight: 700;
            color: #1E293B;
        }
        .alert-box {
            background-color: #FFFBEB;
            border-left: 4px solid #F59E0B;
            padding: 12px 16px;
            border-radius: 4px;
            margin: 12px 0;
            color: #92400E;
            font-size: 0.9rem;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_header():
    """Muestra el encabezado principal de la aplicación."""
    st.markdown(
        """
        <div>
            <div class="main-header">
                <span>🏗️ ObraVision AI</span>
                <span class="badge-poc">PoC Argentina</span>
            </div>
            <div class="sub-header">
                Auditoría dinámica de avance de obra tradicional y cómputo métrico de materiales mediante Visión Artificial (Gemini 2.5 Flash).
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_kpis(hitos: List[HitoObra], config: ProyectoConfig):
    """Renderiza la barra superior de indicadores clave (KPIs) en tiempo real."""
    if not hitos:
        return

    # Obtener el último hito auditado
    ultimo_hito = hitos[-1]
    dia_actual = ultimo_hito.dia
    total_dias = config.plazo_total_dias

    # Calcular avance global
    if ultimo_hito.analisis:
        avance_global = ultimo_hito.analisis.porcentaje_avance_global
        estado = ultimo_hito.analisis.estado_cronograma
        dias_desvio = ultimo_hito.analisis.dias_desvio
    else:
        avance_global = 0.0
        estado = "En Fecha"
        dias_desvio = 0

    # Estado badge class
    if estado == "En Fecha":
        status_class = "status-en-fecha"
        status_icon = "🟢"
    elif estado == "Adelantado":
        status_class = "status-adelantado"
        status_icon = "⚡"
    else:
        status_class = "status-atrasado"
        status_icon = "⚠️"

    desvio_texto = "A término" if dias_desvio == 0 else (
        f"+{dias_desvio} días" if dias_desvio > 0 else f"{dias_desvio} días"
    )

    pct_tiempo = min(round((dia_actual / total_dias) * 100, 1), 100.0)

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            label="📈 Avance Global Acumulado",
            value=f"{avance_global:.1f} %",
            help="Porcentaje acumulado estimado hacia la entrega de vivienda llave en mano.",
        )
        st.progress(min(max(avance_global / 100.0, 0.0), 1.0))

    with col2:
        st.metric(
            label="⏱️ Día Actual / Plazo Total",
            value=f"Día {dia_actual}",
            delta=f"Plazo: {total_dias} días ({pct_tiempo}% transcurrido)",
            delta_color="off",
            help="Día cronológico del último salto analizado respecto al plazo contractual.",
        )

    with col3:
        delta_color = "normal" if dias_desvio <= 0 else "inverse"
        st.metric(
            label="📅 Estado del Cronograma",
            value=f"{status_icon} {estado}",
            delta=f"Desvío: {desvio_texto}",
            delta_color=delta_color,
            help="Evaluación del ritmo constructivo real contra el cronograma previsto.",
        )

    with col4:
        st.metric(
            label="📷 Hitos Auditados",
            value=f"{len(hitos)} registros",
            delta=f"Día 0 + {len(hitos) - 1} avances" if len(hitos) > 1 else "Línea Base inicial",
            delta_color="off",
            help="Cantidad de fotografías analizadas secuencialmente en el proyecto.",
        )

    st.markdown("---")


def render_timeline(hitos: List[HitoObra]):
    """
    Renderiza la galería cronológica de fotos y auditorías en tarjetas desplegables
    o comparativas de foto anterior vs foto nueva.
    """
    if not hitos:
        st.info("Aún no se han registrado hitos en la obra.")
        return

    st.subheader("🗓️ Línea de Tiempo de Hitos Auditados")

    # Mostrar hitos en orden inverso (más reciente primero) o cronológico
    for idx in range(len(hitos) - 1, -1, -1):
        hito = hitos[idx]

        if hito.es_linea_base:
            # Hito Día 0
            with st.expander(f"📍 Hito 0 — Día 0: Calibración y Terreno Inicial (Línea Base)", expanded=(len(hitos) == 1)):
                col_img, col_info = st.columns([1.2, 1])
                with col_img:
                    st.image(hito.foto_bytes, caption=f"Foto Inicial (Día 0) — Archivo: {hito.nombre_archivo}", use_container_width=True)
                with col_info:
                    st.markdown("#### 🎯 Calibración Métrica Inicial")
                    st.markdown(
                        """
                        - **Día de Registro:** Día 0 (Inicio de obra).
                        - **Propósito:** Imagen de anclaje métrico tridimensional.
                        - **Marcador en el Suelo:** Permite a la IA calibrar dimensiones, espesores y volúmenes para todos los saltos posteriores.
                        - **Estado:** ✅ Terreno calibrado.
                        """
                    )
        else:
            # Hito de avance
            analisis = hito.analisis
            dia_anterior = hitos[idx - 1].dia
            dias_delta = hito.dia - dia_anterior

            status_badge = ""
            if analisis:
                if analisis.estado_cronograma == "En Fecha":
                    status_badge = "🟢 En Fecha"
                elif analisis.estado_cronograma == "Adelantado":
                    status_badge = f"⚡ Adelantado ({analisis.dias_desvio}d)"
                else:
                    status_badge = f"⚠️ Atrasado (+{analisis.dias_desvio}d)"

            titulo = f"🏗️ Hito {idx} — Día {hito.dia} | {analisis.etapa_detectada if analisis else 'Avance registrado'} | {status_badge}"

            with st.expander(titulo, expanded=(idx == len(hitos) - 1)):
                # Comparativa visual de fotos
                st.markdown(f"##### 📸 Comparativa Visual: Día {dia_anterior} ➡️ Día {hito.dia} (+{dias_delta} días de labor)")
                col_prev, col_curr = st.columns(2)

                with col_prev:
                    st.image(
                        hitos[idx - 1].foto_bytes,
                        caption=f"Foto Anterior (Día {dia_anterior})",
                        use_container_width=True
                    )
                with col_curr:
                    st.image(
                        hito.foto_bytes,
                        caption=f"Foto Actual (Día {hito.dia}) — Archivo: {hito.nombre_archivo}",
                        use_container_width=True
                    )

                if analisis:
                    # Resumen técnico y avance
                    c1, c2 = st.columns([2, 1])
                    with c1:
                        st.markdown("**🔍 Resumen Técnico de Cambios Observados:**")
                        st.write(analisis.resumen_tecnico)
                    with c2:
                        st.markdown("**📊 Métricas del Salto:**")
                        st.markdown(f"- **Avance Acumulado:** `{analisis.porcentaje_avance_global:.1f} %`")
                        st.markdown(f"- **Diagnóstico:** `{analisis.estado_cronograma}` ({analisis.dias_desvio} días)")

                    # Alerta técnica de auditoría
                    if analisis.alerta_auditoria:
                        st.warning(f"**⚠️ Alerta de Auditoría / Control Técnico:** {analisis.alerta_auditoria}")

                    # Tabla de materiales consumidos en este salto
                    st.markdown("**🧱 Materiales Consumidos Exclusivamente en este Intervalo:**")
                    if analisis.materiales_consumidos:
                        mat_data = [
                            {
                                "Material": m.material,
                                "Unidad": m.unidad,
                                "Cantidad Estimada": round(m.cantidad_estimada, 2),
                                "Justificación Visual y Cómputo": m.justificacion_visual
                            }
                            for m in analisis.materiales_consumidos
                        ]
                        df_mat = pd.DataFrame(mat_data)
                        st.dataframe(df_mat, use_container_width=True, hide_index=True)
                    else:
                        st.info("No se registraron consumos de materiales específicos en este intervalo.")


import json
import streamlit.components.v1 as components


def render_graficos(hitos: List[HitoObra], config: ProyectoConfig):
    """
    Renderiza la Curva de Avance de Obra en formato extendido con un gadget lateral
    interactivo que se actualiza en tiempo real al pasar el mouse por cada hito (Día X).
    """
    hitos_con_analisis = [h for h in hitos if h.analisis is not None]

    if not hitos_con_analisis:
        st.info("Registrá al menos un salto de avance (Foto Día X) para visualizar la curva de avance y su gadget interactivo.")
        return

    # Construir lista estructurada de hitos para el gadget y la curva
    milestones_data = []

    # Hito 0 (Línea Base / Calibración)
    milestones_data.append({
        "dia": 0,
        "etapa": "Línea Base / Calibración Métrica",
        "avance": 0.0,
        "estado": "En Fecha",
        "desvio": 0,
        "resumen": "Terreno inicial nivelado con marcador de referencia en suelo para calibración métrica tridimensional.",
    })

    # Hitos de avance consecutivos
    for h in hitos_con_analisis:
        milestones_data.append({
            "dia": h.dia,
            "etapa": h.analisis.etapa_detectada if h.analisis else "Avance registrado",
            "avance": round(h.analisis.porcentaje_avance_global, 1) if h.analisis else 0.0,
            "estado": h.analisis.estado_cronograma if h.analisis else "En Fecha",
            "desvio": h.analisis.dias_desvio if h.analisis else 0,
            "resumen": h.analisis.resumen_tecnico if h.analisis else "Sin descripción técnica registrada.",
        })

    puntos_dias = [m["dia"] for m in milestones_data]
    puntos_avance = [m["avance"] for m in milestones_data]

    # Construir figura Plotly
    fig_curva = go.Figure()

    # Línea teórica de referencia (Plan contractual)
    fig_curva.add_trace(go.Scatter(
        x=[0, config.plazo_total_dias],
        y=[0.0, 100.0],
        mode='lines',
        name=f'Plan Teórico ({config.plazo_total_dias} días)',
        line=dict(color='#94A3B8', dash='dash', width=2),
        hoverinfo='skip'
    ))

    # Línea real auditada con marcadores destacados
    fig_curva.add_trace(go.Scatter(
        x=puntos_dias,
        y=puntos_avance,
        mode='lines+markers+text',
        name='Avance Real Auditado',
        text=[f"{p:.1f}%" for p in puntos_avance],
        textposition="top left",
        textfont=dict(size=11, color='#0F172A'),
        line=dict(color='#0284C7', width=3.5),
        marker=dict(size=12, color='#0369A1', line=dict(color='#FFFFFF', width=2.5)),
        hovertemplate="<b>Día %{x}</b><br>Avance: %{y:.1f}%<extra>Punto Auditado</extra>"
    ))

    max_x = max(config.plazo_total_dias, max(puntos_dias) + 15)
    fig_curva.update_layout(
        title="📈 Curva de Avance de Obra: Real Auditado vs. Cronograma Teórico",
        xaxis_title="Días Corridos de Obra",
        yaxis_title="% Avance Acumulado",
        yaxis=dict(range=[0, 105], gridcolor='#F1F5F9'),
        xaxis=dict(range=[-5, max_x], gridcolor='#F1F5F9'),
        template="plotly_white",
        height=420,
        margin=dict(l=35, r=15, t=45, b=35),
        legend=dict(orientation="h", yanchor="bottom", y=-0.25, xanchor="center", x=0.5),
    )

    chart_spec_json = fig_curva.to_json()
    milestones_json = json.dumps(milestones_data, ensure_ascii=False)

    html_template = """
<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<script src="https://cdn.plot.ly/plotly-2.35.2.min.js"></script>
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body {
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
    background: transparent;
    color: #0F172A;
    padding: 0;
    overflow: hidden;
  }
  .interactive-container {
    display: flex;
    flex-direction: row;
    gap: 16px;
    align-items: stretch;
    width: 100%;
    height: 450px;
  }
  .chart-col {
    flex: 1 1 70%;
    background: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 12px;
    padding: 8px 12px;
    box-shadow: 0 1px 3px rgba(0,0,0,0.04);
  }
  .gadget-col {
    flex: 0 0 30%;
    min-width: 280px;
    max-width: 350px;
    background: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 12px;
    padding: 16px 18px;
    box-shadow: 0 2px 8px rgba(0,0,0,0.06);
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }
  .gadget-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    border-bottom: 1px solid #F1F5F9;
    padding-bottom: 8px;
    margin-bottom: 10px;
  }
  .gadget-tag {
    font-size: 0.72rem;
    font-weight: 700;
    color: #64748B;
    text-transform: uppercase;
    letter-spacing: 0.05em;
  }
  .day-badge {
    background: #0284C7;
    color: white;
    font-weight: 700;
    font-size: 0.92rem;
    padding: 3px 12px;
    border-radius: 9999px;
  }
  .metric-row {
    background: #F8FAFC;
    border-radius: 8px;
    padding: 8px 12px;
    margin-bottom: 10px;
    display: flex;
    justify-content: space-between;
    align-items: center;
  }
  .metric-val {
    font-size: 1.35rem;
    font-weight: 700;
    color: #0284C7;
  }
  .status-badge {
    padding: 3px 8px;
    border-radius: 6px;
    font-size: 0.72rem;
    font-weight: 600;
  }
  .status-en-fecha { background: #DCFCE7; color: #166534; border: 1px solid #86EFAC; }
  .status-adelantado { background: #E0F2FE; color: #0369A1; border: 1px solid #7DD3FC; }
  .status-atrasado { background: #FEE2E2; color: #991B1B; border: 1px solid #FCA5A5; }
  
  .progress-bar-bg {
    background: #E2E8F0;
    height: 5px;
    border-radius: 9999px;
    overflow: hidden;
    margin-bottom: 12px;
  }
  .progress-bar-fill {
    background: #0284C7;
    height: 100%;
    transition: width 0.25s ease;
  }

  .section-label {
    font-size: 0.70rem;
    font-weight: 700;
    color: #64748B;
    text-transform: uppercase;
    letter-spacing: 0.03em;
    margin-bottom: 3px;
  }
  .etapa-text {
    font-size: 0.90rem;
    font-weight: 600;
    color: #0F172A;
    background: #F1F5F9;
    padding: 8px 10px;
    border-radius: 6px;
    border-left: 3px solid #0284C7;
    margin-bottom: 10px;
    line-height: 1.3;
  }
  .desc-text {
    font-size: 0.82rem;
    color: #334155;
    line-height: 1.4;
    background: #FAFAFA;
    padding: 8px 10px;
    border-radius: 6px;
    border: 1px solid #F1F5F9;
    margin-bottom: 10px;
    max-height: 110px;
    overflow-y: auto;
  }
  .gadget-footer {
    border-top: 1px solid #F1F5F9;
    padding-top: 8px;
    font-size: 0.72rem;
    color: #94A3B8;
    text-align: center;
  }
</style>
</head>
<body>
<div class="interactive-container">
  <div class="chart-col">
    <div id="plotly-curve" style="width: 100%; height: 420px;"></div>
  </div>
  <div class="gadget-col" id="gadget-panel">
    <!-- Gadget reactivo actualizado al pasar el cursor o clickear -->
  </div>
</div>

<script>
  var milestones = __MILESTONES_DATA__;
  var chartSpec = __CHART_SPEC_DATA__;
  var pinnedIndex = null;

  var chartDiv = document.getElementById('plotly-curve');
  Plotly.newPlot(chartDiv, chartSpec.data, chartSpec.layout, {
    responsive: true,
    displayModeBar: false
  });

  function escapeHtml(text) {
    if (!text) return '';
    return String(text)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#039;");
  }

  function renderGadget(index) {
    if (index < 0 || index >= milestones.length) return;
    var m = milestones[index];

    var badgeClass = 'status-en-fecha';
    var statusIcon = '🟢';
    if (m.estado === 'Adelantado') {
      badgeClass = 'status-adelantado';
      statusIcon = '⚡';
    } else if (m.estado === 'Atrasado') {
      badgeClass = 'status-atrasado';
      statusIcon = '⚠️';
    }

    var dayTitle = m.dia === 0 ? 'Día 0 (Inicio)' : 'Día ' + m.dia;
    var pct = Math.min(Math.max(m.avance, 0), 100);

    var html = `
      <div>
        <div class="gadget-header">
          <span class="gadget-tag">📍 DETALLE DE AVANCE</span>
          <span class="day-badge">${dayTitle}</span>
        </div>

        <div class="metric-row">
          <div>
            <div class="section-label">Avance Acumulado</div>
            <div class="metric-val">${m.avance.toFixed(1)}%</div>
          </div>
          <span class="status-badge ${badgeClass}">${statusIcon} ${m.estado}</span>
        </div>

        <div class="progress-bar-bg">
          <div class="progress-bar-fill" style="width: ${pct}%;"></div>
        </div>

        <div class="section-label">Avance Realizado:</div>
        <div class="etapa-text">${escapeHtml(m.etapa)}</div>

        <div class="section-label">Descripción de Cambios:</div>
        <div class="desc-text">${escapeHtml(m.resumen)}</div>
      </div>

      <div class="gadget-footer">
        👆 Pasa el cursor por cada punto del gráfico para auditar cada hito
      </div>
    `;

    document.getElementById('gadget-panel').innerHTML = html;
  }

  // Render inicial con el hito más reciente
  renderGadget(milestones.length - 1);

  // Evento Hover: actualizar el gadget lateral al pasar el mouse por cualquier punto de la curva real
  chartDiv.on('plotly_hover', function(data) {
    if (data && data.points && data.points.length > 0) {
      var pt = data.points[0];
      if (pt.curveNumber === 1 || (pt.data && pt.data.name && pt.data.name.indexOf('Avance Real') !== -1)) {
        renderGadget(pt.pointIndex);
      }
    }
  });

  // Evento Unhover: regresar al hito fijado o al último hito
  chartDiv.on('plotly_unhover', function() {
    var returnIdx = pinnedIndex !== null ? pinnedIndex : (milestones.length - 1);
    renderGadget(returnIdx);
  });

  // Evento Click: fijar el hito
  chartDiv.on('plotly_click', function(data) {
    if (data && data.points && data.points.length > 0) {
      var pt = data.points[0];
      if (pt.curveNumber === 1 || (pt.data && pt.data.name && pt.data.name.indexOf('Avance Real') !== -1)) {
        pinnedIndex = pt.pointIndex;
        renderGadget(pt.pointIndex);
      }
    }
  });
</script>
</body>
</html>
    """

    final_html = html_template.replace("__MILESTONES_DATA__", milestones_json).replace("__CHART_SPEC_DATA__", chart_spec_json)
    components.html(final_html, height=460)


def render_materiales_consolidado(hitos: List[HitoObra]):
    """Muestra el cómputo métrico consolidado acumulado de todos los materiales."""
    hitos_con_analisis = [h for h in hitos if h.analisis is not None]
    if not hitos_con_analisis:
        return

    st.subheader("📦 Cómputo Métrico Acumulado Total de Materiales")
    st.caption("Consolidación acumulada desde el Día 0 hasta la última fotografía auditada.")

    todos_materiales = []
    for h in hitos_con_analisis:
        for m in h.analisis.materiales_consumidos:
            todos_materiales.append({
                "Material": m.material.strip(),
                "Unidad": m.unidad.strip(),
                "Cantidad": m.cantidad_estimada,
                "Día": h.dia
            })

    if not todos_materiales:
        st.info("No hay materiales registrados.")
        return

    df_todos = pd.DataFrame(todos_materiales)

    # Agrupar por Material y Unidad
    df_consolidado = df_todos.groupby(["Material", "Unidad"], as_index=False).agg(
        Total_Consumido=("Cantidad", "sum"),
        Veces_Utilizado=("Día", "count")
    )
    df_consolidado["Total_Consumido"] = df_consolidado["Total_Consumido"].round(2)
    df_consolidado = df_consolidado.sort_values(by="Total_Consumido", ascending=False)

    col_t1, col_t2 = st.columns([1.3, 1])

    with col_t1:
        st.dataframe(
            df_consolidado.rename(columns={
                "Total_Consumido": "Total Acumulado",
                "Veces_Utilizado": "N° Saltos Detectado"
            }),
            use_container_width=True,
            hide_index=True
        )

        # Botón para descargar CSV
        csv_data = df_consolidado.to_csv(index=False).encode('utf-8')
        st.download_button(
            label="📥 Descargar Cómputo Acumulado en CSV",
            data=csv_data,
            file_name="computo_materiales_acumulado.csv",
            mime="text/csv",
        )

    with col_t2:
        # Gráfico horizontal de barras de acumulados
        fig_totales = px.bar(
            df_consolidado,
            y="Material",
            x="Total_Consumido",
            color="Unidad",
            orientation="h",
            text="Total_Consumido",
            title="Volumen Acumulado por Material",
            template="plotly_white",
        )
        fig_totales.update_traces(texttemplate='%{text:.1f}', textposition='outside')
        fig_totales.update_layout(
            yaxis={'categoryorder': 'total ascending'},
            height=320,
            margin=dict(l=10, r=20, t=30, b=20),
        )
        st.plotly_chart(fig_totales, use_container_width=True)
