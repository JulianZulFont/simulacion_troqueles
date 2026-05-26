import pandas as pd

from dash import Dash, html, dcc, Input, Output, dash_table
import plotly.express as px

from simulacion import ejecutar_simulacion
from visual_simulacion import crear_figura_visual


# ============================================================
# APP DASH
# ============================================================

app = Dash(__name__)
app.title = "Simulación de Abastecimiento y Ensamble"


# ============================================================
# ESTILOS
# ============================================================

COLOR_FONDO = "#17212b"
COLOR_PANEL = "#233044"
COLOR_TARJETA = "#26364d"
COLOR_TEXTO = "#89bfff"
COLOR_TEXTO_SUAVE = "#c9ddff"
COLOR_ACENTO = "#24f0c3"
COLOR_BORDE = "#3f6f9f"


def estilo_tarjeta():
    return {
        "backgroundColor": COLOR_TARJETA,
        "padding": "24px",
        "borderRadius": "10px",
        "border": f"1px solid {COLOR_BORDE}",
        "boxShadow": "0 4px 12px rgba(0,0,0,0.35)",
        "height": "100%"
    }


def estilo_panel():
    return {
        "backgroundColor": COLOR_PANEL,
        "padding": "20px",
        "borderRadius": "10px",
        "boxShadow": "0 4px 12px rgba(0,0,0,0.35)"
    }


def aplicar_estilo_figura(fig, x_title, y_title):
    fig.update_layout(
        paper_bgcolor=COLOR_PANEL,
        plot_bgcolor=COLOR_PANEL,
        font_color=COLOR_TEXTO_SUAVE,
        xaxis_title=x_title,
        yaxis_title=y_title,
        legend_title="",
        margin=dict(l=40, r=20, t=20, b=40)
    )
    fig.update_xaxes(gridcolor="#446080")
    fig.update_yaxes(gridcolor="#446080")
    return fig


# ============================================================
# LAYOUT
# ============================================================

app.layout = html.Div(
    style={"backgroundColor": COLOR_FONDO, "minHeight": "100vh", "padding": "25px", "fontFamily": "Arial"},
    children=[
        html.Div(
            style={"display": "flex", "justifyContent": "space-between", "alignItems": "center", "marginBottom": "25px"},
            children=[
                html.Div([
                    html.H1("SIMULACIÓN DE ABASTECIMIENTO Y ENSAMBLE", style={"color": COLOR_TEXTO, "letterSpacing": "2px", "margin": "0"}),
                    html.P("Modelo SimPy conectado con interfaz Dash y visualización 2D", style={"color": COLOR_TEXTO_SUAVE, "marginTop": "6px"})
                ]),
                html.Div("Dash + SimPy", style={"color": COLOR_ACENTO, "fontWeight": "bold", "fontSize": "18px"})
            ]
        ),

        html.Div(
            style={**estilo_panel(), "marginBottom": "25px"},
            children=[
                html.H3("Parámetros de simulación y ensamble", style={"color": COLOR_TEXTO, "marginTop": "0"}),
                html.Div(
                    style={"display": "grid", "gridTemplateColumns": "repeat(4, 1fr)", "gap": "15px"},
                    children=[
                        html.Div([html.Label("Tiempo de simulación (min)", style={"color": COLOR_TEXTO_SUAVE}), dcc.Input(id="input-tiempo", type="number", value=240, min=10, step=10, style={"width": "100%", "padding": "8px"})]),
                        html.Div([html.Label("Número de mesas", style={"color": COLOR_TEXTO_SUAVE}), dcc.Input(id="input-mesas", type="number", value=3, min=1, step=1, style={"width": "100%", "padding": "8px"})]),
                        html.Div([html.Label("Unidades por hora por mesa", style={"color": COLOR_TEXTO_SUAVE}), dcc.Input(id="input-tasa", type="number", value=12, min=1, step=1, style={"width": "100%", "padding": "8px"})]),
                        html.Div([html.Label("Consumo parte A", style={"color": COLOR_TEXTO_SUAVE}), dcc.Input(id="input-consumo-a", type="number", value=1, min=1, step=1, style={"width": "100%", "padding": "8px"})]),
                        html.Div([html.Label("Consumo parte B", style={"color": COLOR_TEXTO_SUAVE}), dcc.Input(id="input-consumo-b", type="number", value=1, min=1, step=1, style={"width": "100%", "padding": "8px"})]),
                        html.Div([html.Label("Consumo parte C", style={"color": COLOR_TEXTO_SUAVE}), dcc.Input(id="input-consumo-c", type="number", value=1, min=1, step=1, style={"width": "100%", "padding": "8px"})]),
                    ]
                )
            ]
        ),

        html.Div(
            style={**estilo_panel(), "marginBottom": "25px"},
            children=[
                html.H3("Parámetros de abastecimiento", style={"color": COLOR_TEXTO, "marginTop": "0"}),
                html.P("Estas cantidades y tiempos controlan el ciclo del abastecedor en cada viaje.", style={"color": COLOR_TEXTO_SUAVE, "marginTop": "0", "marginBottom": "18px"}),
                html.Div(
                    style={"display": "grid", "gridTemplateColumns": "repeat(4, 1fr)", "gap": "15px"},
                    children=[
                        html.Div([html.Label("Cantidad A por viaje", style={"color": COLOR_TEXTO_SUAVE}), dcc.Input(id="input-cantidad-a-viaje", type="number", value=10, min=0, step=1, style={"width": "100%", "padding": "8px"})]),
                        html.Div([html.Label("Cantidad B por viaje", style={"color": COLOR_TEXTO_SUAVE}), dcc.Input(id="input-cantidad-b-viaje", type="number", value=10, min=0, step=1, style={"width": "100%", "padding": "8px"})]),
                        html.Div([html.Label("Cantidad C por viaje", style={"color": COLOR_TEXTO_SUAVE}), dcc.Input(id="input-cantidad-c-viaje", type="number", value=10, min=0, step=1, style={"width": "100%", "padding": "8px"})]),
                        html.Div([html.Label("Tiempo ida (min)", style={"color": COLOR_TEXTO_SUAVE}), dcc.Input(id="input-tiempo-ir", type="number", value=3, min=0, step=0.5, style={"width": "100%", "padding": "8px"})]),
                        html.Div([html.Label("Tiempo recoger (min)", style={"color": COLOR_TEXTO_SUAVE}), dcc.Input(id="input-tiempo-recoger", type="number", value=2, min=0, step=0.5, style={"width": "100%", "padding": "8px"})]),
                        html.Div([html.Label("Tiempo llevar (min)", style={"color": COLOR_TEXTO_SUAVE}), dcc.Input(id="input-tiempo-llevar", type="number", value=5, min=0, step=0.5, style={"width": "100%", "padding": "8px"})]),
                        html.Div([html.Label("Tiempo entregar (min)", style={"color": COLOR_TEXTO_SUAVE}), dcc.Input(id="input-tiempo-entregar", type="number", value=1, min=0, step=0.5, style={"width": "100%", "padding": "8px"})]),
                        html.Div([html.Label("Tiempo regresar (min)", style={"color": COLOR_TEXTO_SUAVE}), dcc.Input(id="input-tiempo-regresar", type="number", value=4, min=0, step=0.5, style={"width": "100%", "padding": "8px"})]),
                    ]
                )
            ]
        ),

        html.Div(
            style={**estilo_panel(), "marginBottom": "25px"},
            children=[
                html.H3("Simulación visual del proceso", style={"color": COLOR_TEXTO, "textAlign": "center", "marginTop": "0"}),
                html.P("Mueve el slider para ver cómo cambian las mesas, inventarios y estado del abastecedor.", style={"color": COLOR_TEXTO_SUAVE, "textAlign": "center"}),
                dcc.Slider(id="slider-minuto-visual", min=0, max=240, step=1, value=0, marks=None, tooltip={"placement": "bottom", "always_visible": True}),
                dcc.Graph(id="grafico-visual-simulacion")
            ]
        ),

        html.Div(
            style={"display": "grid", "gridTemplateColumns": "2fr 1fr", "gap": "25px", "marginBottom": "25px"},
            children=[
                html.Div(style=estilo_panel(), children=[html.H3("Cantidad de piezas abastecidas por instante", style={"color": COLOR_TEXTO, "textAlign": "center"}), dcc.Graph(id="grafico-entregas")]),
                html.Div(
                    style={"display": "grid", "gridTemplateRows": "1fr 1fr 1fr", "gap": "20px"},
                    children=[
                        html.Div(style=estilo_tarjeta(), children=[html.H4("Total piezas abastecidas", style={"color": COLOR_TEXTO_SUAVE, "margin": "0"}), html.H2(id="tarjeta-total-entregado", style={"color": COLOR_ACENTO, "fontSize": "42px", "margin": "15px 0 0 0"})]),
                        html.Div(style=estilo_tarjeta(), children=[html.H4("Momentos de espera", style={"color": COLOR_TEXTO_SUAVE, "margin": "0"}), html.H2(id="tarjeta-total-esperas", style={"color": COLOR_ACENTO, "fontSize": "42px", "margin": "15px 0 0 0"})]),
                        html.Div(style=estilo_tarjeta(), children=[html.H4("Total unidades ensambladas", style={"color": COLOR_TEXTO_SUAVE, "margin": "0"}), html.H2(id="tarjeta-total-produccion", style={"color": COLOR_ACENTO, "fontSize": "42px", "margin": "15px 0 0 0"})]),
                    ]
                )
            ]
        ),

        html.Div(
            style={"display": "grid", "gridTemplateColumns": "1fr 1fr", "gap": "25px", "marginBottom": "25px"},
            children=[
                html.Div(style=estilo_panel(), children=[html.H3("Tiempos muertos por mesa", style={"color": COLOR_TEXTO, "textAlign": "center"}), dcc.Graph(id="grafico-tiempos-muertos")]),
                html.Div(style=estilo_panel(), children=[html.H3("Unidades ensambladas por mesa", style={"color": COLOR_TEXTO, "textAlign": "center"}), dcc.Graph(id="grafico-produccion-mesa")])
            ]
        ),

        html.Div(
            style={"display": "grid", "gridTemplateColumns": "1.5fr 1fr", "gap": "25px"},
            children=[
                html.Div(style=estilo_panel(), children=[html.H3("Unidades ensambladas acumuladas en el tiempo", style={"color": COLOR_TEXTO, "textAlign": "center"}), dcc.Graph(id="grafico-produccion-tiempo")]),
                html.Div(style=estilo_panel(), children=[html.H3("Resumen por mesa", style={"color": COLOR_TEXTO, "textAlign": "center"}), html.Div(id="tabla-resumen")])
            ]
        ),

        html.Div(
            style={"display": "grid", "gridTemplateColumns": "1fr 2fr", "gap": "25px", "marginTop": "25px"},
            children=[
                html.Div(style=estilo_panel(), children=[html.H3("Inventario total final por pieza", style={"color": COLOR_TEXTO, "textAlign": "center"}), dcc.Graph(id="grafico-inventario-final")]),
                html.Div(style=estilo_panel(), children=[html.H3("Logs por instante de simulación", style={"color": COLOR_TEXTO, "textAlign": "center"}), html.P("Cada fila muestra el estado del abastecedor, las unidades ensambladas acumuladas y el inventario total del sistema.", style={"color": COLOR_TEXTO_SUAVE, "marginTop": "0"}), html.Div(id="tabla-logs")])
            ]
        )
    ]
)


@app.callback(
    Output("grafico-entregas", "figure"),
    Output("tarjeta-total-entregado", "children"),
    Output("tarjeta-total-esperas", "children"),
    Output("tarjeta-total-produccion", "children"),
    Output("grafico-tiempos-muertos", "figure"),
    Output("grafico-produccion-mesa", "figure"),
    Output("grafico-produccion-tiempo", "figure"),
    Output("tabla-resumen", "children"),
    Output("grafico-inventario-final", "figure"),
    Output("tabla-logs", "children"),
    Output("grafico-visual-simulacion", "figure"),
    Output("slider-minuto-visual", "max"),
    Input("input-tiempo", "value"),
    Input("input-mesas", "value"),
    Input("input-tasa", "value"),
    Input("input-consumo-a", "value"),
    Input("input-consumo-b", "value"),
    Input("input-consumo-c", "value"),
    Input("input-cantidad-a-viaje", "value"),
    Input("input-cantidad-b-viaje", "value"),
    Input("input-cantidad-c-viaje", "value"),
    Input("input-tiempo-ir", "value"),
    Input("input-tiempo-recoger", "value"),
    Input("input-tiempo-llevar", "value"),
    Input("input-tiempo-entregar", "value"),
    Input("input-tiempo-regresar", "value"),
    Input("slider-minuto-visual", "value")
)
def actualizar_dashboard(
    tiempo_simulacion,
    num_mesas,
    unidades_por_hora,
    consumo_a,
    consumo_b,
    consumo_c,
    cantidad_a_viaje,
    cantidad_b_viaje,
    cantidad_c_viaje,
    tiempo_ir,
    tiempo_recoger,
    tiempo_llevar,
    tiempo_entregar,
    tiempo_regresar,
    minuto_visual
):
    tiempo_simulacion = tiempo_simulacion or 240
    num_mesas = num_mesas or 3
    unidades_por_hora = unidades_por_hora or 12
    consumo_a = consumo_a or 1
    consumo_b = consumo_b or 1
    consumo_c = consumo_c or 1
    cantidad_a_viaje = cantidad_a_viaje if cantidad_a_viaje is not None else 10
    cantidad_b_viaje = cantidad_b_viaje if cantidad_b_viaje is not None else 10
    cantidad_c_viaje = cantidad_c_viaje if cantidad_c_viaje is not None else 10
    tiempo_ir = tiempo_ir if tiempo_ir is not None else 3
    tiempo_recoger = tiempo_recoger if tiempo_recoger is not None else 2
    tiempo_llevar = tiempo_llevar if tiempo_llevar is not None else 5
    tiempo_entregar = tiempo_entregar if tiempo_entregar is not None else 1
    tiempo_regresar = tiempo_regresar if tiempo_regresar is not None else 4
    minuto_visual = minuto_visual or 0

    resultados = ejecutar_simulacion(
        tiempo_simulacion=tiempo_simulacion,
        num_mesas=num_mesas,
        cantidad_a_viaje=cantidad_a_viaje,
        cantidad_b_viaje=cantidad_b_viaje,
        cantidad_c_viaje=cantidad_c_viaje,
        unidades_por_hora=unidades_por_hora,
        consumo_a=consumo_a,
        consumo_b=consumo_b,
        consumo_c=consumo_c,
        tiempo_ir=tiempo_ir,
        tiempo_recoger=tiempo_recoger,
        tiempo_llevar=tiempo_llevar,
        tiempo_entregar=tiempo_entregar,
        tiempo_regresar=tiempo_regresar
    )

    df_entregas = resultados["entregas"]
    df_esperas = resultados["esperas"]
    df_produccion = resultados["produccion"]
    df_resumen = resultados["resumen"]
    df_logs_sistema = resultados["logs_sistema"]
    df_logs_mesas = resultados["logs_mesas"]

    fig_visual = crear_figura_visual(df_logs_sistema, df_logs_mesas, minuto_visual)

    if len(df_entregas) > 0:
        df_entregas_agrupado = df_entregas.groupby(["minuto", "parte"], as_index=False)["cantidad_entregada"].sum()
        fig_entregas = px.bar(df_entregas_agrupado, x="minuto", y="cantidad_entregada", color="parte", barmode="group")
    else:
        fig_entregas = px.bar(title="Sin entregas")
    fig_entregas = aplicar_estilo_figura(fig_entregas, "Minuto", "Cantidad abastecida")

    total_entregado = int(df_entregas["cantidad_entregada"].sum()) if len(df_entregas) > 0 else 0
    total_esperas = int(len(df_esperas)) if len(df_esperas) > 0 else 0
    total_produccion = int(df_produccion["unidad_ensamblada"].sum()) if len(df_produccion) > 0 else 0

    if len(df_esperas) > 0:
        df_esperas_agrupado = df_esperas.groupby("mesa", as_index=False)["tiempo_muerto"].sum()
        fig_esperas = px.bar(df_esperas_agrupado, x="mesa", y="tiempo_muerto")
    else:
        fig_esperas = px.bar(title="Sin tiempos muertos")
    fig_esperas = aplicar_estilo_figura(fig_esperas, "Mesa", "Tiempo muerto acumulado")

    if len(df_produccion) > 0:
        df_produccion_mesa = df_produccion.groupby("mesa", as_index=False)["unidad_ensamblada"].sum()
        fig_produccion_mesa = px.bar(df_produccion_mesa, x="mesa", y="unidad_ensamblada")
    else:
        fig_produccion_mesa = px.bar(title="Sin producción")
    fig_produccion_mesa = aplicar_estilo_figura(fig_produccion_mesa, "Mesa", "Unidades ensambladas")

    if len(df_produccion) > 0:
        df_produccion_tiempo = df_produccion.groupby(["minuto", "mesa"], as_index=False)["unidad_ensamblada"].sum()
        df_produccion_tiempo = df_produccion_tiempo.sort_values(["mesa", "minuto"])
        df_produccion_tiempo["unidades_acumuladas"] = df_produccion_tiempo.groupby("mesa")["unidad_ensamblada"].cumsum()
        df_produccion_tiempo["mesa"] = df_produccion_tiempo["mesa"].astype(str)
        fig_produccion_tiempo = px.line(df_produccion_tiempo, x="minuto", y="unidades_acumuladas", color="mesa", markers=True)
    else:
        fig_produccion_tiempo = px.line(title="Sin producción")
    fig_produccion_tiempo = aplicar_estilo_figura(fig_produccion_tiempo, "Minuto", "Unidades ensambladas acumuladas")

    tabla_resumen = html.Table(
        style={"width": "100%", "borderCollapse": "collapse", "color": COLOR_TEXTO_SUAVE},
        children=[
            html.Thead(html.Tr([
                html.Th("Mesa", style={"borderBottom": f"1px solid {COLOR_BORDE}", "padding": "8px"}),
                html.Th("Unidades", style={"borderBottom": f"1px solid {COLOR_BORDE}", "padding": "8px"}),
                html.Th("T. muerto", style={"borderBottom": f"1px solid {COLOR_BORDE}", "padding": "8px"}),
                html.Th("A final", style={"borderBottom": f"1px solid {COLOR_BORDE}", "padding": "8px"}),
                html.Th("B final", style={"borderBottom": f"1px solid {COLOR_BORDE}", "padding": "8px"}),
                html.Th("C final", style={"borderBottom": f"1px solid {COLOR_BORDE}", "padding": "8px"}),
            ])),
            html.Tbody([
                html.Tr([
                    html.Td(int(fila["mesa"]), style={"padding": "8px", "textAlign": "center"}),
                    html.Td(int(fila["unidades_ensambladas"]), style={"padding": "8px", "textAlign": "center"}),
                    html.Td(int(fila["tiempo_muerto"]), style={"padding": "8px", "textAlign": "center"}),
                    html.Td(int(fila["inventario_A_final"]), style={"padding": "8px", "textAlign": "center"}),
                    html.Td(int(fila["inventario_B_final"]), style={"padding": "8px", "textAlign": "center"}),
                    html.Td(int(fila["inventario_C_final"]), style={"padding": "8px", "textAlign": "center"}),
                ])
                for _, fila in df_resumen.iterrows()
            ])
        ]
    )

    if len(df_logs_sistema) > 0:
        ultimo_log = df_logs_sistema.iloc[-1]
        df_inventario_final = pd.DataFrame({
            "pieza": ["A", "B", "C"],
            "inventario_total": [ultimo_log["inventario_A_total"], ultimo_log["inventario_B_total"], ultimo_log["inventario_C_total"]]
        })
        fig_inventario = px.bar(df_inventario_final, x="pieza", y="inventario_total")
    else:
        fig_inventario = px.bar(title="Sin inventario")
    fig_inventario = aplicar_estilo_figura(fig_inventario, "Pieza", "Inventario total final")

    tabla_logs = dash_table.DataTable(
        data=df_logs_sistema.to_dict("records"),
        columns=[
            {"name": "Minuto", "id": "minuto"},
            {"name": "Estado abastecedor", "id": "estado_abastecedor"},
            {"name": "Mesa objetivo", "id": "mesa_objetivo"},
            {"name": "Unidades ensambladas acum.", "id": "unidades_ensambladas_acumuladas"},
            {"name": "Inventario A total", "id": "inventario_A_total"},
            {"name": "Inventario B total", "id": "inventario_B_total"},
            {"name": "Inventario C total", "id": "inventario_C_total"},
        ],
        page_size=12,
        sort_action="native",
        filter_action="native",
        style_table={"overflowX": "auto", "maxHeight": "470px", "overflowY": "auto"},
        style_header={"backgroundColor": COLOR_TARJETA, "color": COLOR_TEXTO, "fontWeight": "bold", "border": f"1px solid {COLOR_BORDE}"},
        style_cell={"backgroundColor": COLOR_PANEL, "color": COLOR_TEXTO_SUAVE, "border": f"1px solid {COLOR_BORDE}", "padding": "8px", "textAlign": "center", "fontFamily": "Arial", "fontSize": "13px"},
        style_data_conditional=[{"if": {"column_id": "estado_abastecedor"}, "textAlign": "left", "minWidth": "240px"}]
    )

    return (
        fig_entregas,
        total_entregado,
        total_esperas,
        total_produccion,
        fig_esperas,
        fig_produccion_mesa,
        fig_produccion_tiempo,
        tabla_resumen,
        fig_inventario,
        tabla_logs,
        fig_visual,
        int(tiempo_simulacion)
    )


if __name__ == "__main__":
    app.run(debug=True)
