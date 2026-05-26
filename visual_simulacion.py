import plotly.graph_objects as go


def _posiciones_mesas(num_mesas):
    posiciones = {}

    if num_mesas == 1:
        posiciones[1] = (8, 3)
        return posiciones

    separacion = 6 / max(num_mesas - 1, 1)

    for i in range(1, num_mesas + 1):
        y = 6 - (i - 1) * separacion
        posiciones[i] = (8, y)

    return posiciones


def _posicion_abastecedor(etapa, mesa_objetivo, posiciones):
    almacen_x = 0
    almacen_y = 3

    if mesa_objetivo in posiciones:
        mesa_x, mesa_y = posiciones[mesa_objetivo]
    else:
        mesa_x, mesa_y = almacen_x, almacen_y

    if etapa in ["inicio", "disponible", "inicia_viaje"]:
        return almacen_x, almacen_y
    if etapa == "yendo_por_carga":
        return 1.2, almacen_y
    if etapa == "recogiendo":
        return 2.0, almacen_y
    if etapa == "llevando":
        return 5.0, (almacen_y + mesa_y) / 2
    if etapa == "entregando":
        return mesa_x - 0.7, mesa_y
    if etapa == "regresando":
        return 3.2, (almacen_y + mesa_y) / 2

    return almacen_x, almacen_y


def crear_figura_visual(df_logs_sistema, df_logs_mesas, minuto):
    """
    Crea una visualización 2D del sistema:
    - Almacén.
    - Mesas.
    - Ícono de abastecedor.
    - Inventarios por mesa.
    - Estado de cada mesa.
    """

    if df_logs_sistema is None or len(df_logs_sistema) == 0:
        fig = go.Figure()
        fig.update_layout(title="Sin datos de simulación")
        return fig

    minuto = int(minuto)

    df_sistema = df_logs_sistema[df_logs_sistema["minuto"] <= minuto]

    if len(df_sistema) == 0:
        fila_sistema = df_logs_sistema.iloc[0]
    else:
        fila_sistema = df_sistema.iloc[-1]

    minuto_real = int(fila_sistema["minuto"])
    df_mesas = df_logs_mesas[df_logs_mesas["minuto"] == minuto_real]

    if len(df_mesas) == 0:
        df_mesas = df_logs_mesas[df_logs_mesas["minuto"] <= minuto_real]
        df_mesas = df_mesas.sort_values("minuto").groupby("mesa", as_index=False).tail(1)

    num_mesas = int(df_logs_mesas["mesa"].max()) if len(df_logs_mesas) > 0 else 1
    posiciones = _posiciones_mesas(num_mesas)

    mesa_objetivo = int(fila_sistema["mesa_objetivo"])
    etapa = str(fila_sistema["etapa_abastecedor"])
    estado_abastecedor = str(fila_sistema["estado_abastecedor"])

    x_carro, y_carro = _posicion_abastecedor(etapa, mesa_objetivo, posiciones)

    fig = go.Figure()

    # Almacén
    fig.add_trace(
        go.Scatter(
            x=[0],
            y=[3],
            mode="markers+text",
            marker=dict(size=42),
            text=["🏭<br>Almacén"],
            textposition="bottom center",
            name="Almacén",
            hovertemplate="Almacén<extra></extra>"
        )
    )

    # Camino principal
    fig.add_trace(
        go.Scatter(
            x=[0.5, 8],
            y=[3, 3],
            mode="lines",
            line=dict(width=2, dash="dash"),
            name="Ruta",
            hoverinfo="skip"
        )
    )

    # Mesas
    for _, fila in df_mesas.iterrows():
        mesa = int(fila["mesa"])
        x, y = posiciones[mesa]

        estado_mesa = str(fila["estado_mesa"])
        inv_a = int(fila["inventario_A"])
        inv_b = int(fila["inventario_B"])
        inv_c = int(fila["inventario_C"])
        unidades = int(fila["unidades_ensambladas"])

        simbolo = "🟢" if estado_mesa == "Ensamblando" else "🔴"

        texto = (
            f"{simbolo} Mesa {mesa}<br>"
            f"A:{inv_a} | B:{inv_b} | C:{inv_c}<br>"
            f"Ens:{unidades}<br>"
            f"{estado_mesa}"
        )

        fig.add_trace(
            go.Scatter(
                x=[x],
                y=[y],
                mode="markers+text",
                marker=dict(size=52),
                text=[texto],
                textposition="middle right",
                name=f"Mesa {mesa}",
                hovertemplate=(
                    f"Mesa {mesa}<br>"
                    f"Estado: {estado_mesa}<br>"
                    f"Inventario A: {inv_a}<br>"
                    f"Inventario B: {inv_b}<br>"
                    f"Inventario C: {inv_c}<br>"
                    f"Unidades ensambladas: {unidades}"
                    "<extra></extra>"
                )
            )
        )

        # Línea secundaria hacia cada mesa
        fig.add_trace(
            go.Scatter(
                x=[8, x],
                y=[3, y],
                mode="lines",
                line=dict(width=1, dash="dot"),
                showlegend=False,
                hoverinfo="skip"
            )
        )

    # Abastecedor
    fig.add_trace(
        go.Scatter(
            x=[x_carro],
            y=[y_carro],
            mode="markers+text",
            marker=dict(size=46),
            text=["🚗"],
            textposition="top center",
            name="Abastecedor",
            hovertemplate=(
                f"Estado: {estado_abastecedor}<br>"
                f"Mesa objetivo: {mesa_objetivo}<br>"
                f"Minuto: {minuto_real}"
                "<extra></extra>"
            )
        )
    )

    fig.add_annotation(
        x=4.2,
        y=7.0,
        text=f"Minuto {minuto_real} | Abastecedor: {estado_abastecedor}",
        showarrow=False,
        font=dict(size=14)
    )

    fig.update_layout(
        paper_bgcolor="#233044",
        plot_bgcolor="#233044",
        font_color="#c9ddff",
        height=520,
        margin=dict(l=20, r=20, t=40, b=20),
        xaxis=dict(visible=False, range=[-1, 10]),
        yaxis=dict(visible=False, range=[-0.5, 7.5]),
        showlegend=False
    )

    return fig
