
import simpy
import pandas as pd

from dash import Dash, html, dcc, Input, Output, dash_table
import plotly.express as px


# ============================================================
# FUNCIÓN PRINCIPAL DE SIMULACIÓN
# ============================================================

def ejecutar_simulacion(
    tiempo_simulacion,
    num_mesas,
    cantidad_a_viaje,
    cantidad_b_viaje,
    cantidad_c_viaje,
    unidades_por_hora,
    consumo_a,
    consumo_b,
    consumo_c,
    tiempo_ir,
    tiempo_recoger,
    tiempo_llevar,
    tiempo_entregar,
    tiempo_regresar
):
    """
    Simula un sistema con:
    - 1 abastecedor
    - N mesas de ensamble
    - Partes A, B y C
    - El abastecedor puede llevar cantidades diferentes de A, B y C en el mismo viaje
    - El abastecedor prioriza la mesa con menor capacidad de producción posible
    - Las cantidades entregadas por viaje se controlan desde Dash
    """

    # -----------------------------
    # Validaciones sencillas
    # -----------------------------
    tiempo_simulacion = int(tiempo_simulacion)
    num_mesas = int(num_mesas)
    cantidad_a_viaje = int(cantidad_a_viaje)
    cantidad_b_viaje = int(cantidad_b_viaje)
    cantidad_c_viaje = int(cantidad_c_viaje)
    unidades_por_hora = float(unidades_por_hora)
    consumo_a = int(consumo_a)
    consumo_b = int(consumo_b)
    consumo_c = int(consumo_c)

    tiempo_ir = float(tiempo_ir)
    tiempo_recoger = float(tiempo_recoger)
    tiempo_llevar = float(tiempo_llevar)
    tiempo_entregar = float(tiempo_entregar)
    tiempo_regresar = float(tiempo_regresar)

    if tiempo_simulacion <= 0:
        tiempo_simulacion = 60

    if num_mesas <= 0:
        num_mesas = 1

    if cantidad_a_viaje < 0:
        cantidad_a_viaje = 0

    if cantidad_b_viaje < 0:
        cantidad_b_viaje = 0

    if cantidad_c_viaje < 0:
        cantidad_c_viaje = 0

    if cantidad_a_viaje == 0 and cantidad_b_viaje == 0 and cantidad_c_viaje == 0:
        cantidad_a_viaje = 1

    if unidades_por_hora <= 0:
        unidades_por_hora = 1

    if consumo_a <= 0:
        consumo_a = 1

    if consumo_b <= 0:
        consumo_b = 1

    if consumo_c <= 0:
        consumo_c = 1

    if tiempo_ir < 0:
        tiempo_ir = 0

    if tiempo_recoger < 0:
        tiempo_recoger = 0

    if tiempo_llevar < 0:
        tiempo_llevar = 0

    if tiempo_entregar < 0:
        tiempo_entregar = 0

    if tiempo_regresar < 0:
        tiempo_regresar = 0

    tiempo_por_unidad = 60 / unidades_por_hora

    # -----------------------------
    # Inventario por mesa
    # -----------------------------
    inventarios = {}

    for mesa in range(1, num_mesas + 1):
        inventarios[mesa] = {
            "A": 0,
            "B": 0,
            "C": 0
        }

    # -----------------------------
    # Producción acumulada por mesa
    # -----------------------------
    unidades_ensambladas = {}

    for mesa in range(1, num_mesas + 1):
        unidades_ensambladas[mesa] = 0

    # -----------------------------
    # Listas para guardar resultados
    # -----------------------------
    eventos = []
    entregas = []
    esperas = []
    produccion = []
    logs_instante = []

    # Estado actual del abastecedor.
    # Lo usamos para construir una tabla de seguimiento minuto a minuto.
    estado_abastecedor = {
        "estado": "Inicializando"
    }

    # -----------------------------
    # Función auxiliar:
    # cuántas unidades puede hacer una mesa con su inventario actual
    # -----------------------------
    def unidades_posibles(mesa):

        posibles_por_a = inventarios[mesa]["A"] // consumo_a
        posibles_por_b = inventarios[mesa]["B"] // consumo_b
        posibles_por_c = inventarios[mesa]["C"] // consumo_c

        return min(posibles_por_a, posibles_por_b, posibles_por_c)

    # -----------------------------
    # Proceso de abastecimiento
    # -----------------------------
    def abastecedor(env):

        viaje = 1

        while True:

            # --------------------------------------
            # 1. Elegir la mesa más crítica
            # --------------------------------------
            mesa_elegida = 1
            menor_unidades_posibles = unidades_posibles(1)

            for mesa in range(2, num_mesas + 1):

                if unidades_posibles(mesa) < menor_unidades_posibles:
                    mesa_elegida = mesa
                    menor_unidades_posibles = unidades_posibles(mesa)

            texto_carga = (
                f"A={cantidad_a_viaje}, "
                f"B={cantidad_b_viaje}, "
                f"C={cantidad_c_viaje}"
            )

            estado_abastecedor["estado"] = f"Inicia viaje {viaje} hacia mesa {mesa_elegida}"

            eventos.append([
                env.now,
                "Abastecimiento",
                mesa_elegida,
                f"Inicia viaje {viaje} para llevar carga: {texto_carga}",
                inventarios[mesa_elegida]["A"],
                inventarios[mesa_elegida]["B"],
                inventarios[mesa_elegida]["C"],
                unidades_ensambladas[mesa_elegida]
            ])

            # Ir por las partes
            estado_abastecedor["estado"] = f"Yendo por carga para mesa {mesa_elegida}"

            eventos.append([
                env.now,
                "Abastecimiento",
                mesa_elegida,
                f"Va por carga: {texto_carga}",
                inventarios[mesa_elegida]["A"],
                inventarios[mesa_elegida]["B"],
                inventarios[mesa_elegida]["C"],
                unidades_ensambladas[mesa_elegida]
            ])
            yield env.timeout(tiempo_ir)

            # Recoger partes
            estado_abastecedor["estado"] = f"Recogiendo carga para mesa {mesa_elegida}"

            eventos.append([
                env.now,
                "Abastecimiento",
                mesa_elegida,
                f"Recoge carga: {texto_carga}",
                inventarios[mesa_elegida]["A"],
                inventarios[mesa_elegida]["B"],
                inventarios[mesa_elegida]["C"],
                unidades_ensambladas[mesa_elegida]
            ])
            yield env.timeout(tiempo_recoger)

            # Llevar partes a la mesa
            estado_abastecedor["estado"] = f"Llevando carga a mesa {mesa_elegida}"

            eventos.append([
                env.now,
                "Abastecimiento",
                mesa_elegida,
                f"Lleva carga a mesa {mesa_elegida}: {texto_carga}",
                inventarios[mesa_elegida]["A"],
                inventarios[mesa_elegida]["B"],
                inventarios[mesa_elegida]["C"],
                unidades_ensambladas[mesa_elegida]
            ])
            yield env.timeout(tiempo_llevar)

            # Entregar partes.
            estado_abastecedor["estado"] = f"Entregando carga en mesa {mesa_elegida}"

            # Aquí se afecta directamente el inventario de la mesa elegida.
            inventarios[mesa_elegida]["A"] += cantidad_a_viaje
            inventarios[mesa_elegida]["B"] += cantidad_b_viaje
            inventarios[mesa_elegida]["C"] += cantidad_c_viaje

            eventos.append([
                env.now,
                "Abastecimiento",
                mesa_elegida,
                f"Entrega carga: {texto_carga}",
                inventarios[mesa_elegida]["A"],
                inventarios[mesa_elegida]["B"],
                inventarios[mesa_elegida]["C"],
                unidades_ensambladas[mesa_elegida]
            ])

            # Guardamos cada parte entregada como un registro independiente.
            # Esto permite que el gráfico por parte siga funcionando.
            if cantidad_a_viaje > 0:
                entregas.append([env.now, mesa_elegida, "A", cantidad_a_viaje])

            if cantidad_b_viaje > 0:
                entregas.append([env.now, mesa_elegida, "B", cantidad_b_viaje])

            if cantidad_c_viaje > 0:
                entregas.append([env.now, mesa_elegida, "C", cantidad_c_viaje])

            # Tiempo de entrega física
            yield env.timeout(tiempo_entregar)

            # Regresar al punto de abastecimiento
            estado_abastecedor["estado"] = "Regresando al punto de abastecimiento"

            eventos.append([
                env.now,
                "Abastecimiento",
                mesa_elegida,
                "Regresa al punto de abastecimiento",
                inventarios[mesa_elegida]["A"],
                inventarios[mesa_elegida]["B"],
                inventarios[mesa_elegida]["C"],
                unidades_ensambladas[mesa_elegida]
            ])
            yield env.timeout(tiempo_regresar)

            eventos.append([
                env.now,
                "Abastecimiento",
                mesa_elegida,
                f"Termina viaje {viaje}",
                inventarios[mesa_elegida]["A"],
                inventarios[mesa_elegida]["B"],
                inventarios[mesa_elegida]["C"],
                unidades_ensambladas[mesa_elegida]
            ])

            estado_abastecedor["estado"] = "Disponible para siguiente viaje"

            viaje += 1

    # -----------------------------
    # Proceso de ensamble por mesa
    # -----------------------------
    def mesa_ensamble(env, mesa):

        while True:

            tiene_partes = (
                inventarios[mesa]["A"] >= consumo_a and
                inventarios[mesa]["B"] >= consumo_b and
                inventarios[mesa]["C"] >= consumo_c
            )

            if tiene_partes:

                eventos.append([
                    env.now,
                    "Ensamble",
                    mesa,
                    "Inicia ensamble de una unidad",
                    inventarios[mesa]["A"],
                    inventarios[mesa]["B"],
                    inventarios[mesa]["C"],
                    unidades_ensambladas[mesa]
                ])

                # Consumir partes
                inventarios[mesa]["A"] -= consumo_a
                inventarios[mesa]["B"] -= consumo_b
                inventarios[mesa]["C"] -= consumo_c

                # Tiempo de ensamble
                yield env.timeout(tiempo_por_unidad)

                # Registrar producto terminado
                unidades_ensambladas[mesa] += 1

                produccion.append([
                    env.now,
                    mesa,
                    1
                ])

                eventos.append([
                    env.now,
                    "Ensamble",
                    mesa,
                    f"Termina unidad #{unidades_ensambladas[mesa]}",
                    inventarios[mesa]["A"],
                    inventarios[mesa]["B"],
                    inventarios[mesa]["C"],
                    unidades_ensambladas[mesa]
                ])

            else:

                eventos.append([
                    env.now,
                    "Ensamble",
                    mesa,
                    "Espera por falta de partes",
                    inventarios[mesa]["A"],
                    inventarios[mesa]["B"],
                    inventarios[mesa]["C"],
                    unidades_ensambladas[mesa]
                ])

                esperas.append([
                    env.now,
                    mesa,
                    1
                ])

                # Espera 1 minuto y vuelve a revisar
                yield env.timeout(1)

    # -----------------------------
    # Proceso monitor:
    # guarda una foto del sistema en cada minuto
    # -----------------------------
    def monitor_sistema(env):

        while True:

            inventario_total_a = 0
            inventario_total_b = 0
            inventario_total_c = 0
            total_ensamblado = 0

            for mesa in range(1, num_mesas + 1):
                inventario_total_a += inventarios[mesa]["A"]
                inventario_total_b += inventarios[mesa]["B"]
                inventario_total_c += inventarios[mesa]["C"]
                total_ensamblado += unidades_ensambladas[mesa]

            logs_instante.append([
                env.now,
                estado_abastecedor["estado"],
                total_ensamblado,
                inventario_total_a,
                inventario_total_b,
                inventario_total_c
            ])

            yield env.timeout(1)

    # -----------------------------
    # Crear ambiente SimPy
    # -----------------------------
    env = simpy.Environment()

    # Un solo abastecedor
    env.process(abastecedor(env))

    # Monitor del sistema minuto a minuto
    env.process(monitor_sistema(env))

    # Una mesa de ensamble por cada mesa
    for mesa in range(1, num_mesas + 1):
        env.process(mesa_ensamble(env, mesa))

    # Correr simulación
    env.run(until=tiempo_simulacion)

    # -----------------------------
    # DataFrames de salida
    # -----------------------------
    df_eventos = pd.DataFrame(
        eventos,
        columns=[
            "minuto",
            "proceso",
            "mesa",
            "actividad",
            "inventario_A",
            "inventario_B",
            "inventario_C",
            "unidades_ensambladas"
        ]
    )

    df_entregas = pd.DataFrame(
        entregas,
        columns=[
            "minuto",
            "mesa",
            "parte",
            "cantidad_entregada"
        ]
    )

    df_esperas = pd.DataFrame(
        esperas,
        columns=[
            "minuto",
            "mesa",
            "tiempo_muerto"
        ]
    )

    df_produccion = pd.DataFrame(
        produccion,
        columns=[
            "minuto",
            "mesa",
            "unidad_ensamblada"
        ]
    )

    df_resumen = pd.DataFrame({
        "mesa": list(unidades_ensambladas.keys()),
        "unidades_ensambladas": list(unidades_ensambladas.values()),
        "inventario_A_final": [inventarios[mesa]["A"] for mesa in unidades_ensambladas.keys()],
        "inventario_B_final": [inventarios[mesa]["B"] for mesa in unidades_ensambladas.keys()],
        "inventario_C_final": [inventarios[mesa]["C"] for mesa in unidades_ensambladas.keys()],
    })

    if len(df_esperas) > 0:
        df_tiempo_muerto = df_esperas.groupby("mesa", as_index=False)["tiempo_muerto"].sum()
        df_resumen = df_resumen.merge(df_tiempo_muerto, on="mesa", how="left")
    else:
        df_resumen["tiempo_muerto"] = 0

    df_resumen["tiempo_muerto"] = df_resumen["tiempo_muerto"].fillna(0)

    df_logs = pd.DataFrame(
        logs_instante,
        columns=[
            "minuto",
            "estado_abastecedor",
            "unidades_ensambladas_acumuladas",
            "inventario_A_total",
            "inventario_B_total",
            "inventario_C_total"
        ]
    )

    return df_eventos, df_entregas, df_esperas, df_produccion, df_resumen, df_logs


# ============================================================
# APP DASH
# ============================================================

app = Dash(__name__)
app.title = "Laboratorio Lean - Simulación de Abastecimiento y Ensamble"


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
    style={
        "backgroundColor": COLOR_FONDO,
        "minHeight": "100vh",
        "padding": "25px",
        "fontFamily": "Arial"
    },
    children=[

        # ----------------------------------------------------
        # ENCABEZADO
        # ----------------------------------------------------
        html.Div(
            style={
                "display": "flex",
                "justifyContent": "space-between",
                "alignItems": "center",
                "marginBottom": "25px"
            },
            children=[
                html.Div([
                    html.H1(
                        "LABORATORIO LEAN - SIMULACIÓN DE ABASTECIMIENTO Y ENSAMBLE",
                        style={
                            "color": COLOR_TEXTO,
                            "letterSpacing": "2px",
                            "margin": "0"
                        }
                    ),
                    html.P(
                        "Modelo SimPy conectado con interfaz Dash",
                        style={
                            "color": COLOR_TEXTO_SUAVE,
                            "marginTop": "6px"
                        }
                    )
                ]),

                html.Div(
                    "Dash + SimPy",
                    style={
                        "color": COLOR_ACENTO,
                        "fontWeight": "bold",
                        "fontSize": "18px"
                    }
                )
            ]
        ),

        # ----------------------------------------------------
        # PANEL DE PARÁMETROS
        # ----------------------------------------------------
        html.Div(
            style={
                **estilo_panel(),
                "marginBottom": "25px"
            },
            children=[

                html.H3(
                    "Parámetros de simulación",
                    style={
                        "color": COLOR_TEXTO,
                        "marginTop": "0"
                    }
                ),

                html.Div(
                    style={
                        "display": "grid",
                        "gridTemplateColumns": "repeat(4, 1fr)",
                        "gap": "15px"
                    },
                    children=[

                        html.Div([
                            html.Label("Tiempo de simulación (min)", style={"color": COLOR_TEXTO_SUAVE}),
                            dcc.Input(
                                id="input-tiempo",
                                type="number",
                                value=240,
                                min=10,
                                step=10,
                                style={"width": "100%", "padding": "8px"}
                            )
                        ]),

                        html.Div([
                            html.Label("Número de mesas", style={"color": COLOR_TEXTO_SUAVE}),
                            dcc.Input(
                                id="input-mesas",
                                type="number",
                                value=3,
                                min=1,
                                step=1,
                                style={"width": "100%", "padding": "8px"}
                            )
                        ]),

                        html.Div([
                            html.Label("Unidades por hora por mesa", style={"color": COLOR_TEXTO_SUAVE}),
                            dcc.Input(
                                id="input-tasa",
                                type="number",
                                value=12,
                                min=1,
                                step=1,
                                style={"width": "100%", "padding": "8px"}
                            )
                        ]),

                        html.Div([
                            html.Label("Consumo parte A", style={"color": COLOR_TEXTO_SUAVE}),
                            dcc.Input(
                                id="input-consumo-a",
                                type="number",
                                value=1,
                                min=1,
                                step=1,
                                style={"width": "100%", "padding": "8px"}
                            )
                        ]),

                        html.Div([
                            html.Label("Consumo parte B", style={"color": COLOR_TEXTO_SUAVE}),
                            dcc.Input(
                                id="input-consumo-b",
                                type="number",
                                value=1,
                                min=1,
                                step=1,
                                style={"width": "100%", "padding": "8px"}
                            )
                        ]),

                        html.Div([
                            html.Label("Consumo parte C", style={"color": COLOR_TEXTO_SUAVE}),
                            dcc.Input(
                                id="input-consumo-c",
                                type="number",
                                value=1,
                                min=1,
                                step=1,
                                style={"width": "100%", "padding": "8px"}
                            )
                        ]),
                    ]
                )
            ]
        ),

        # ----------------------------------------------------
        # PANEL DE PARÁMETROS DE ABASTECIMIENTO
        # ----------------------------------------------------
        html.Div(
            style={
                **estilo_panel(),
                "marginBottom": "25px"
            },
            children=[

                html.H3(
                    "Parámetros de abastecimiento",
                    style={
                        "color": COLOR_TEXTO,
                        "marginTop": "0"
                    }
                ),

                html.P(
                    "Estas cantidades y tiempos controlan el ciclo del abastecedor en cada viaje.",
                    style={
                        "color": COLOR_TEXTO_SUAVE,
                        "marginTop": "0",
                        "marginBottom": "18px"
                    }
                ),

                html.Div(
                    style={
                        "display": "grid",
                        "gridTemplateColumns": "repeat(4, 1fr)",
                        "gap": "15px"
                    },
                    children=[

                        html.Div([
                            html.Label("Cantidad A por viaje", style={"color": COLOR_TEXTO_SUAVE}),
                            dcc.Input(
                                id="input-cantidad-a-viaje",
                                type="number",
                                value=10,
                                min=0,
                                step=1,
                                style={"width": "100%", "padding": "8px"}
                            )
                        ]),

                        html.Div([
                            html.Label("Cantidad B por viaje", style={"color": COLOR_TEXTO_SUAVE}),
                            dcc.Input(
                                id="input-cantidad-b-viaje",
                                type="number",
                                value=10,
                                min=0,
                                step=1,
                                style={"width": "100%", "padding": "8px"}
                            )
                        ]),

                        html.Div([
                            html.Label("Cantidad C por viaje", style={"color": COLOR_TEXTO_SUAVE}),
                            dcc.Input(
                                id="input-cantidad-c-viaje",
                                type="number",
                                value=10,
                                min=0,
                                step=1,
                                style={"width": "100%", "padding": "8px"}
                            )
                        ]),

                        html.Div([
                            html.Label("Tiempo ida (min)", style={"color": COLOR_TEXTO_SUAVE}),
                            dcc.Input(
                                id="input-tiempo-ir",
                                type="number",
                                value=3,
                                min=0,
                                step=0.5,
                                style={"width": "100%", "padding": "8px"}
                            )
                        ]),

                        html.Div([
                            html.Label("Tiempo recoger (min)", style={"color": COLOR_TEXTO_SUAVE}),
                            dcc.Input(
                                id="input-tiempo-recoger",
                                type="number",
                                value=2,
                                min=0,
                                step=0.5,
                                style={"width": "100%", "padding": "8px"}
                            )
                        ]),

                        html.Div([
                            html.Label("Tiempo llevar (min)", style={"color": COLOR_TEXTO_SUAVE}),
                            dcc.Input(
                                id="input-tiempo-llevar",
                                type="number",
                                value=5,
                                min=0,
                                step=0.5,
                                style={"width": "100%", "padding": "8px"}
                            )
                        ]),

                        html.Div([
                            html.Label("Tiempo entregar (min)", style={"color": COLOR_TEXTO_SUAVE}),
                            dcc.Input(
                                id="input-tiempo-entregar",
                                type="number",
                                value=1,
                                min=0,
                                step=0.5,
                                style={"width": "100%", "padding": "8px"}
                            )
                        ]),

                        html.Div([
                            html.Label("Tiempo regresar (min)", style={"color": COLOR_TEXTO_SUAVE}),
                            dcc.Input(
                                id="input-tiempo-regresar",
                                type="number",
                                value=4,
                                min=0,
                                step=0.5,
                                style={"width": "100%", "padding": "8px"}
                            )
                        ]),
                    ]
                )
            ]
        ),

        # ----------------------------------------------------
        # PRIMERA FILA: GRÁFICO DE ENTREGAS + TARJETAS
        # ----------------------------------------------------
        html.Div(
            style={
                "display": "grid",
                "gridTemplateColumns": "2fr 1fr",
                "gap": "25px",
                "marginBottom": "25px"
            },
            children=[

                html.Div(
                    style=estilo_panel(),
                    children=[
                        html.H3(
                            "Cantidad de piezas abastecidas por instante",
                            style={
                                "color": COLOR_TEXTO,
                                "textAlign": "center"
                            }
                        ),
                        dcc.Graph(id="grafico-entregas")
                    ]
                ),

                html.Div(
                    style={
                        "display": "grid",
                        "gridTemplateRows": "1fr 1fr 1fr",
                        "gap": "20px"
                    },
                    children=[

                        html.Div(
                            style=estilo_tarjeta(),
                            children=[
                                html.H4(
                                    "Total piezas abastecidas",
                                    style={
                                        "color": COLOR_TEXTO_SUAVE,
                                        "margin": "0"
                                    }
                                ),
                                html.H2(
                                    id="tarjeta-total-entregado",
                                    style={
                                        "color": COLOR_ACENTO,
                                        "fontSize": "42px",
                                        "margin": "15px 0 0 0"
                                    }
                                )
                            ]
                        ),

                        html.Div(
                            style=estilo_tarjeta(),
                            children=[
                                html.H4(
                                    "Momentos de espera",
                                    style={
                                        "color": COLOR_TEXTO_SUAVE,
                                        "margin": "0"
                                    }
                                ),
                                html.H2(
                                    id="tarjeta-total-esperas",
                                    style={
                                        "color": COLOR_ACENTO,
                                        "fontSize": "42px",
                                        "margin": "15px 0 0 0"
                                    }
                                )
                            ]
                        ),

                        html.Div(
                            style=estilo_tarjeta(),
                            children=[
                                html.H4(
                                    "Total unidades ensambladas",
                                    style={
                                        "color": COLOR_TEXTO_SUAVE,
                                        "margin": "0"
                                    }
                                ),
                                html.H2(
                                    id="tarjeta-total-produccion",
                                    style={
                                        "color": COLOR_ACENTO,
                                        "fontSize": "42px",
                                        "margin": "15px 0 0 0"
                                    }
                                )
                            ]
                        )
                    ]
                )
            ]
        ),

        # ----------------------------------------------------
        # SEGUNDA FILA: TIEMPOS MUERTOS + PRODUCCIÓN POR MESA
        # ----------------------------------------------------
        html.Div(
            style={
                "display": "grid",
                "gridTemplateColumns": "1fr 1fr",
                "gap": "25px",
                "marginBottom": "25px"
            },
            children=[

                html.Div(
                    style=estilo_panel(),
                    children=[
                        html.H3(
                            "Tiempos muertos por mesa",
                            style={
                                "color": COLOR_TEXTO,
                                "textAlign": "center"
                            }
                        ),
                        dcc.Graph(id="grafico-tiempos-muertos")
                    ]
                ),

                html.Div(
                    style=estilo_panel(),
                    children=[
                        html.H3(
                            "Unidades ensambladas por mesa",
                            style={
                                "color": COLOR_TEXTO,
                                "textAlign": "center"
                            }
                        ),
                        dcc.Graph(id="grafico-produccion-mesa")
                    ]
                )
            ]
        ),

        # ----------------------------------------------------
        # TERCERA FILA: PRODUCCIÓN POR INSTANTE + RESUMEN
        # ----------------------------------------------------
        html.Div(
            style={
                "display": "grid",
                "gridTemplateColumns": "1.5fr 1fr",
                "gap": "25px"
            },
            children=[

                html.Div(
                    style=estilo_panel(),
                    children=[
                        html.H3(
                            "Unidades ensambladas acumuladas en el tiempo",
                            style={
                                "color": COLOR_TEXTO,
                                "textAlign": "center"
                            }
                        ),
                        dcc.Graph(id="grafico-produccion-tiempo")
                    ]
                ),

                html.Div(
                    style=estilo_panel(),
                    children=[
                        html.H3(
                            "Resumen por mesa",
                            style={
                                "color": COLOR_TEXTO,
                                "textAlign": "center"
                            }
                        ),
                        html.Div(id="tabla-resumen")
                    ]
                )
            ]
        ),

        # ----------------------------------------------------
        # FILA FINAL: INVENTARIO TOTAL + LOGS DE SIMULACIÓN
        # ----------------------------------------------------
        html.Div(
            style={
                "display": "grid",
                "gridTemplateColumns": "1fr 2fr",
                "gap": "25px",
                "marginTop": "25px"
            },
            children=[

                html.Div(
                    style=estilo_panel(),
                    children=[
                        html.H3(
                            "Inventario total final por pieza",
                            style={
                                "color": COLOR_TEXTO,
                                "textAlign": "center"
                            }
                        ),
                        dcc.Graph(id="grafico-inventario-final")
                    ]
                ),

                html.Div(
                    style=estilo_panel(),
                    children=[
                        html.H3(
                            "Logs por instante de simulación",
                            style={
                                "color": COLOR_TEXTO,
                                "textAlign": "center"
                            }
                        ),
                        html.P(
                            "Cada fila muestra el estado del abastecedor, las unidades ensambladas acumuladas y el inventario total del sistema.",
                            style={
                                "color": COLOR_TEXTO_SUAVE,
                                "marginTop": "0"
                            }
                        ),
                        html.Div(id="tabla-logs")
                    ]
                )
            ]
        )
    ]
)


# ============================================================
# CALLBACK
# ============================================================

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
    Input("input-tiempo", "value"),
    Input("input-mesas", "value"),
    Input("input-cantidad-a-viaje", "value"),
    Input("input-cantidad-b-viaje", "value"),
    Input("input-cantidad-c-viaje", "value"),
    Input("input-tasa", "value"),
    Input("input-consumo-a", "value"),
    Input("input-consumo-b", "value"),
    Input("input-consumo-c", "value"),
    Input("input-tiempo-ir", "value"),
    Input("input-tiempo-recoger", "value"),
    Input("input-tiempo-llevar", "value"),
    Input("input-tiempo-entregar", "value"),
    Input("input-tiempo-regresar", "value")
)
def actualizar_dashboard(
    tiempo_simulacion,
    num_mesas,
    cantidad_a_viaje,
    cantidad_b_viaje,
    cantidad_c_viaje,
    unidades_por_hora,
    consumo_a,
    consumo_b,
    consumo_c,
    tiempo_ir,
    tiempo_recoger,
    tiempo_llevar,
    tiempo_entregar,
    tiempo_regresar
):

    # Si algún input está vacío mientras el usuario escribe,
    # dejamos valores por defecto para evitar errores.
    if tiempo_simulacion is None:
        tiempo_simulacion = 240

    if num_mesas is None:
        num_mesas = 3

    if cantidad_a_viaje is None:
        cantidad_a_viaje = 10

    if cantidad_b_viaje is None:
        cantidad_b_viaje = 10

    if cantidad_c_viaje is None:
        cantidad_c_viaje = 10

    if unidades_por_hora is None:
        unidades_por_hora = 12

    if consumo_a is None:
        consumo_a = 1

    if consumo_b is None:
        consumo_b = 1

    if consumo_c is None:
        consumo_c = 1

    if tiempo_ir is None:
        tiempo_ir = 3

    if tiempo_recoger is None:
        tiempo_recoger = 2

    if tiempo_llevar is None:
        tiempo_llevar = 5

    if tiempo_entregar is None:
        tiempo_entregar = 1

    if tiempo_regresar is None:
        tiempo_regresar = 4

    # Ejecutar simulación
    df_eventos, df_entregas, df_esperas, df_produccion, df_resumen, df_logs = ejecutar_simulacion(
        tiempo_simulacion,
        num_mesas,
        cantidad_a_viaje,
        cantidad_b_viaje,
        cantidad_c_viaje,
        unidades_por_hora,
        consumo_a,
        consumo_b,
        consumo_c,
        tiempo_ir,
        tiempo_recoger,
        tiempo_llevar,
        tiempo_entregar,
        tiempo_regresar
    )

    # --------------------------------------------------------
    # Gráfico de piezas abastecidas por instante
    # --------------------------------------------------------
    if len(df_entregas) > 0:

        df_entregas_agrupado = df_entregas.groupby(
            ["minuto", "parte"],
            as_index=False
        )["cantidad_entregada"].sum()

        fig_entregas = px.bar(
            df_entregas_agrupado,
            x="minuto",
            y="cantidad_entregada",
            color="parte",
            barmode="group"
        )

    else:
        fig_entregas = px.bar(title="Sin entregas")

    fig_entregas = aplicar_estilo_figura(
        fig_entregas,
        "Minuto",
        "Cantidad abastecida"
    )

    # --------------------------------------------------------
    # Tarjetas
    # --------------------------------------------------------
    if len(df_entregas) > 0:
        total_entregado = int(df_entregas["cantidad_entregada"].sum())
    else:
        total_entregado = 0

    if len(df_esperas) > 0:
        total_esperas = int(len(df_esperas))
    else:
        total_esperas = 0

    if len(df_produccion) > 0:
        total_produccion = int(df_produccion["unidad_ensamblada"].sum())
    else:
        total_produccion = 0

    # --------------------------------------------------------
    # Gráfico de tiempos muertos por mesa
    # --------------------------------------------------------
    if len(df_esperas) > 0:

        df_esperas_agrupado = df_esperas.groupby(
            "mesa",
            as_index=False
        )["tiempo_muerto"].sum()

        fig_esperas = px.bar(
            df_esperas_agrupado,
            x="mesa",
            y="tiempo_muerto"
        )

    else:
        fig_esperas = px.bar(title="Sin tiempos muertos")

    fig_esperas = aplicar_estilo_figura(
        fig_esperas,
        "Mesa",
        "Tiempo muerto acumulado"
    )

    # --------------------------------------------------------
    # Gráfico de unidades ensambladas por mesa
    # --------------------------------------------------------
    if len(df_produccion) > 0:

        df_produccion_mesa = df_produccion.groupby(
            "mesa",
            as_index=False
        )["unidad_ensamblada"].sum()

        fig_produccion_mesa = px.bar(
            df_produccion_mesa,
            x="mesa",
            y="unidad_ensamblada"
        )

    else:
        fig_produccion_mesa = px.bar(title="Sin producción")

    fig_produccion_mesa = aplicar_estilo_figura(
        fig_produccion_mesa,
        "Mesa",
        "Unidades ensambladas"
    )

    # --------------------------------------------------------
    # Gráfico de unidades ensambladas acumuladas en el tiempo
    # --------------------------------------------------------
    if len(df_produccion) > 0:

        # Agrupamos la producción por instante y por mesa.
        df_produccion_tiempo = df_produccion.groupby(
            ["minuto", "mesa"],
            as_index=False
        )["unidad_ensamblada"].sum()

        # Ordenamos para que el acumulado quede correctamente calculado.
        df_produccion_tiempo = df_produccion_tiempo.sort_values(
            ["mesa", "minuto"]
        )

        # Calculamos el acumulado por mesa.
        df_produccion_tiempo["unidades_acumuladas"] = df_produccion_tiempo.groupby(
            "mesa"
        )["unidad_ensamblada"].cumsum()

        # Convertimos mesa a texto para que Plotly la use como categoría.
        df_produccion_tiempo["mesa"] = df_produccion_tiempo["mesa"].astype(str)

        fig_produccion_tiempo = px.line(
            df_produccion_tiempo,
            x="minuto",
            y="unidades_acumuladas",
            color="mesa",
            markers=True
        )

    else:
        fig_produccion_tiempo = px.line(title="Sin producción")

    fig_produccion_tiempo = aplicar_estilo_figura(
        fig_produccion_tiempo,
        "Minuto",
        "Unidades ensambladas acumuladas"
    )

    # --------------------------------------------------------
    # Tabla resumen
    # --------------------------------------------------------
    tabla_resumen = html.Table(
        style={
            "width": "100%",
            "borderCollapse": "collapse",
            "color": COLOR_TEXTO_SUAVE
        },
        children=[

            html.Thead(
                html.Tr([
                    html.Th("Mesa", style={"borderBottom": f"1px solid {COLOR_BORDE}", "padding": "8px"}),
                    html.Th("Unidades", style={"borderBottom": f"1px solid {COLOR_BORDE}", "padding": "8px"}),
                    html.Th("T. muerto", style={"borderBottom": f"1px solid {COLOR_BORDE}", "padding": "8px"}),
                    html.Th("A final", style={"borderBottom": f"1px solid {COLOR_BORDE}", "padding": "8px"}),
                    html.Th("B final", style={"borderBottom": f"1px solid {COLOR_BORDE}", "padding": "8px"}),
                    html.Th("C final", style={"borderBottom": f"1px solid {COLOR_BORDE}", "padding": "8px"}),
                ])
            ),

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

    # --------------------------------------------------------
    # Gráfico de inventario total final por pieza
    # --------------------------------------------------------
    if len(df_logs) > 0:

        ultimo_log = df_logs.iloc[-1]

        df_inventario_final = pd.DataFrame({
            "pieza": ["A", "B", "C"],
            "inventario_total": [
                ultimo_log["inventario_A_total"],
                ultimo_log["inventario_B_total"],
                ultimo_log["inventario_C_total"]
            ]
        })

        fig_inventario = px.bar(
            df_inventario_final,
            x="pieza",
            y="inventario_total"
        )

    else:
        fig_inventario = px.bar(title="Sin inventario")

    fig_inventario = aplicar_estilo_figura(
        fig_inventario,
        "Pieza",
        "Inventario total final"
    )

    # --------------------------------------------------------
    # Tabla de logs por instante
    # --------------------------------------------------------
    tabla_logs = dash_table.DataTable(
        data=df_logs.to_dict("records"),
        columns=[
            {"name": "Minuto", "id": "minuto"},
            {"name": "Estado abastecedor", "id": "estado_abastecedor"},
            {"name": "Unidades ensambladas acum.", "id": "unidades_ensambladas_acumuladas"},
            {"name": "Inventario A total", "id": "inventario_A_total"},
            {"name": "Inventario B total", "id": "inventario_B_total"},
            {"name": "Inventario C total", "id": "inventario_C_total"},
        ],
        page_size=12,
        sort_action="native",
        filter_action="native",
        style_table={
            "overflowX": "auto",
            "maxHeight": "470px",
            "overflowY": "auto"
        },
        style_header={
            "backgroundColor": COLOR_TARJETA,
            "color": COLOR_TEXTO,
            "fontWeight": "bold",
            "border": f"1px solid {COLOR_BORDE}"
        },
        style_cell={
            "backgroundColor": COLOR_PANEL,
            "color": COLOR_TEXTO_SUAVE,
            "border": f"1px solid {COLOR_BORDE}",
            "padding": "8px",
            "textAlign": "center",
            "fontFamily": "Arial",
            "fontSize": "13px"
        },
        style_data_conditional=[
            {
                "if": {"column_id": "estado_abastecedor"},
                "textAlign": "left",
                "minWidth": "220px"
            }
        ]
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
        tabla_logs
    )


# ============================================================
# EJECUTAR APP
# ============================================================

if __name__ == "__main__":
    app.run(debug=True)
