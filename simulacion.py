import simpy
import pandas as pd


def ejecutar_simulacion(
    tiempo_simulacion=240,
    num_mesas=3,
    cantidad_a_viaje=10,
    cantidad_b_viaje=10,
    cantidad_c_viaje=10,
    unidades_por_hora=12,
    consumo_a=1,
    consumo_b=1,
    consumo_c=1,
    tiempo_ir=3,
    tiempo_recoger=2,
    tiempo_llevar=5,
    tiempo_entregar=1,
    tiempo_regresar=4
):
    """
    Motor de simulación en SimPy.

    Modelo:
    - 1 abastecedor.
    - N mesas de ensamble.
    - Cada mesa tiene inventario propio de A, B y C.
    - El abastecedor entrega una carga mixta A/B/C a una mesa elegida.
    - La mesa consume A/B/C para ensamblar unidades.
    - Se generan DataFrames para gráficos, tablas y visualización tipo planta.
    """

    tiempo_simulacion = int(tiempo_simulacion or 240)
    num_mesas = int(num_mesas or 3)

    cantidad_a_viaje = int(cantidad_a_viaje or 0)
    cantidad_b_viaje = int(cantidad_b_viaje or 0)
    cantidad_c_viaje = int(cantidad_c_viaje or 0)

    unidades_por_hora = float(unidades_por_hora or 12)

    consumo_a = int(consumo_a or 1)
    consumo_b = int(consumo_b or 1)
    consumo_c = int(consumo_c or 1)

    tiempo_ir = float(tiempo_ir or 0)
    tiempo_recoger = float(tiempo_recoger or 0)
    tiempo_llevar = float(tiempo_llevar or 0)
    tiempo_entregar = float(tiempo_entregar or 0)
    tiempo_regresar = float(tiempo_regresar or 0)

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

    tiempo_por_unidad = 60 / unidades_por_hora

    inventarios = {}
    for mesa in range(1, num_mesas + 1):
        inventarios[mesa] = {"A": 0, "B": 0, "C": 0}

    unidades_ensambladas = {}
    for mesa in range(1, num_mesas + 1):
        unidades_ensambladas[mesa] = 0

    estado_mesas = {}
    for mesa in range(1, num_mesas + 1):
        estado_mesas[mesa] = "Esperando material"

    estado_abastecedor = {
        "estado": "Inicializando",
        "mesa_objetivo": 0,
        "etapa": "inicio",
        "viaje": 0
    }

    eventos = []
    entregas = []
    esperas = []
    produccion = []
    logs_sistema = []
    logs_mesas = []

    def unidades_posibles(mesa):
        posibles_por_a = inventarios[mesa]["A"] // consumo_a
        posibles_por_b = inventarios[mesa]["B"] // consumo_b
        posibles_por_c = inventarios[mesa]["C"] // consumo_c
        return min(posibles_por_a, posibles_por_b, posibles_por_c)

    def abastecedor(env):
        viaje = 1

        while True:
            mesa_elegida = 1
            menor_unidades_posibles = unidades_posibles(1)

            for mesa in range(2, num_mesas + 1):
                if unidades_posibles(mesa) < menor_unidades_posibles:
                    mesa_elegida = mesa
                    menor_unidades_posibles = unidades_posibles(mesa)

            texto_carga = f"A={cantidad_a_viaje}, B={cantidad_b_viaje}, C={cantidad_c_viaje}"

            estado_abastecedor["estado"] = f"Inicia viaje {viaje} hacia mesa {mesa_elegida}"
            estado_abastecedor["mesa_objetivo"] = mesa_elegida
            estado_abastecedor["etapa"] = "inicia_viaje"
            estado_abastecedor["viaje"] = viaje

            eventos.append([env.now, "Abastecimiento", mesa_elegida, f"Inicia viaje {viaje} para llevar carga: {texto_carga}", inventarios[mesa_elegida]["A"], inventarios[mesa_elegida]["B"], inventarios[mesa_elegida]["C"], unidades_ensambladas[mesa_elegida]])

            estado_abastecedor["estado"] = f"Yendo por carga para mesa {mesa_elegida}"
            estado_abastecedor["etapa"] = "yendo_por_carga"
            eventos.append([env.now, "Abastecimiento", mesa_elegida, f"Va por carga: {texto_carga}", inventarios[mesa_elegida]["A"], inventarios[mesa_elegida]["B"], inventarios[mesa_elegida]["C"], unidades_ensambladas[mesa_elegida]])
            yield env.timeout(tiempo_ir)

            estado_abastecedor["estado"] = f"Recogiendo carga para mesa {mesa_elegida}"
            estado_abastecedor["etapa"] = "recogiendo"
            eventos.append([env.now, "Abastecimiento", mesa_elegida, f"Recoge carga: {texto_carga}", inventarios[mesa_elegida]["A"], inventarios[mesa_elegida]["B"], inventarios[mesa_elegida]["C"], unidades_ensambladas[mesa_elegida]])
            yield env.timeout(tiempo_recoger)

            estado_abastecedor["estado"] = f"Llevando carga a mesa {mesa_elegida}"
            estado_abastecedor["etapa"] = "llevando"
            eventos.append([env.now, "Abastecimiento", mesa_elegida, f"Lleva carga a mesa {mesa_elegida}: {texto_carga}", inventarios[mesa_elegida]["A"], inventarios[mesa_elegida]["B"], inventarios[mesa_elegida]["C"], unidades_ensambladas[mesa_elegida]])
            yield env.timeout(tiempo_llevar)

            estado_abastecedor["estado"] = f"Entregando carga en mesa {mesa_elegida}"
            estado_abastecedor["etapa"] = "entregando"

            inventarios[mesa_elegida]["A"] += cantidad_a_viaje
            inventarios[mesa_elegida]["B"] += cantidad_b_viaje
            inventarios[mesa_elegida]["C"] += cantidad_c_viaje

            eventos.append([env.now, "Abastecimiento", mesa_elegida, f"Entrega carga: {texto_carga}", inventarios[mesa_elegida]["A"], inventarios[mesa_elegida]["B"], inventarios[mesa_elegida]["C"], unidades_ensambladas[mesa_elegida]])

            if cantidad_a_viaje > 0:
                entregas.append([env.now, mesa_elegida, "A", cantidad_a_viaje])
            if cantidad_b_viaje > 0:
                entregas.append([env.now, mesa_elegida, "B", cantidad_b_viaje])
            if cantidad_c_viaje > 0:
                entregas.append([env.now, mesa_elegida, "C", cantidad_c_viaje])

            yield env.timeout(tiempo_entregar)

            estado_abastecedor["estado"] = "Regresando al punto de abastecimiento"
            estado_abastecedor["etapa"] = "regresando"
            eventos.append([env.now, "Abastecimiento", mesa_elegida, "Regresa al punto de abastecimiento", inventarios[mesa_elegida]["A"], inventarios[mesa_elegida]["B"], inventarios[mesa_elegida]["C"], unidades_ensambladas[mesa_elegida]])
            yield env.timeout(tiempo_regresar)

            estado_abastecedor["estado"] = "Disponible para siguiente viaje"
            estado_abastecedor["mesa_objetivo"] = 0
            estado_abastecedor["etapa"] = "disponible"
            eventos.append([env.now, "Abastecimiento", mesa_elegida, f"Termina viaje {viaje}", inventarios[mesa_elegida]["A"], inventarios[mesa_elegida]["B"], inventarios[mesa_elegida]["C"], unidades_ensambladas[mesa_elegida]])
            viaje += 1

    def mesa_ensamble(env, mesa):
        while True:
            tiene_partes = (
                inventarios[mesa]["A"] >= consumo_a and
                inventarios[mesa]["B"] >= consumo_b and
                inventarios[mesa]["C"] >= consumo_c
            )

            if tiene_partes:
                estado_mesas[mesa] = "Ensamblando"
                eventos.append([env.now, "Ensamble", mesa, "Inicia ensamble de una unidad", inventarios[mesa]["A"], inventarios[mesa]["B"], inventarios[mesa]["C"], unidades_ensambladas[mesa]])

                inventarios[mesa]["A"] -= consumo_a
                inventarios[mesa]["B"] -= consumo_b
                inventarios[mesa]["C"] -= consumo_c

                yield env.timeout(tiempo_por_unidad)

                unidades_ensambladas[mesa] += 1
                produccion.append([env.now, mesa, 1])

                eventos.append([env.now, "Ensamble", mesa, f"Termina unidad #{unidades_ensambladas[mesa]}", inventarios[mesa]["A"], inventarios[mesa]["B"], inventarios[mesa]["C"], unidades_ensambladas[mesa]])
            else:
                estado_mesas[mesa] = "Esperando material"
                eventos.append([env.now, "Ensamble", mesa, "Espera por falta de partes", inventarios[mesa]["A"], inventarios[mesa]["B"], inventarios[mesa]["C"], unidades_ensambladas[mesa]])
                esperas.append([env.now, mesa, 1])
                yield env.timeout(1)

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

                logs_mesas.append([env.now, mesa, estado_mesas[mesa], inventarios[mesa]["A"], inventarios[mesa]["B"], inventarios[mesa]["C"], unidades_ensambladas[mesa], estado_abastecedor["mesa_objetivo"], estado_abastecedor["estado"], estado_abastecedor["etapa"]])

            logs_sistema.append([env.now, estado_abastecedor["estado"], estado_abastecedor["mesa_objetivo"], estado_abastecedor["etapa"], total_ensamblado, inventario_total_a, inventario_total_b, inventario_total_c])
            yield env.timeout(1)

    env = simpy.Environment()
    env.process(abastecedor(env))
    env.process(monitor_sistema(env))

    for mesa in range(1, num_mesas + 1):
        env.process(mesa_ensamble(env, mesa))

    env.run(until=tiempo_simulacion)

    df_eventos = pd.DataFrame(eventos, columns=["minuto", "proceso", "mesa", "actividad", "inventario_A", "inventario_B", "inventario_C", "unidades_ensambladas"])
    df_entregas = pd.DataFrame(entregas, columns=["minuto", "mesa", "parte", "cantidad_entregada"])
    df_esperas = pd.DataFrame(esperas, columns=["minuto", "mesa", "tiempo_muerto"])
    df_produccion = pd.DataFrame(produccion, columns=["minuto", "mesa", "unidad_ensamblada"])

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

    df_logs_sistema = pd.DataFrame(logs_sistema, columns=["minuto", "estado_abastecedor", "mesa_objetivo", "etapa_abastecedor", "unidades_ensambladas_acumuladas", "inventario_A_total", "inventario_B_total", "inventario_C_total"])
    df_logs_mesas = pd.DataFrame(logs_mesas, columns=["minuto", "mesa", "estado_mesa", "inventario_A", "inventario_B", "inventario_C", "unidades_ensambladas", "mesa_objetivo_abastecedor", "estado_abastecedor", "etapa_abastecedor"])

    return {
        "eventos": df_eventos,
        "entregas": df_entregas,
        "esperas": df_esperas,
        "produccion": df_produccion,
        "resumen": df_resumen,
        "logs_sistema": df_logs_sistema,
        "logs_mesas": df_logs_mesas
    }
