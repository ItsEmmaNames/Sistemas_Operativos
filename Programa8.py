import tkinter as tk
from tkinter import messagebox
import random

# ==========================================================
# VARIABLES GLOBALES Y ESTADO DEL SISTEMA
# ==========================================================
TOTAL_MARCOS = 46
TAM_MARCO = 5
MARCOS_SO = 5  # Marcos 41 al 45 reservados para el S.O.
ARCHIVO_SUSPENDIDOS = "suspendidos.txt"

# La memoria es una lista de 46 espacios:
# None = Libre | "SO" = Sistema Operativo | dict = Ocupado por página de un proceso
memoria = [None] * TOTAL_MARCOS
for i in range(41, 46):
    memoria[i] = {"estado": "SO", "id": "SO", "pagina": "-", "ocupado": 5}

cola_nuevos = []
cola_listos = []
cola_bloqueados = []
cola_suspendidos = []  # Nueva cola para procesos en disco
proceso_ejecucion = None
procesos_terminados = []

contador_id = 1
reloj_global = 0
quantum_global = 0
quantum_transcurrido = 0

pausado = False
simulacion_activa = False
ventanas_emergentes = []  # Para cerrar popups (B o T) al presionar 'C'

ventana = tk.Tk()
ventana.geometry("1280x720")
ventana.title("Simulador de Procesos: Round-Robin con Paginación y Suspendidos")

frame_inicio = tk.Frame(ventana)
frame_simulador = tk.Frame(ventana)

# Guardaremos las referencias gráficas de los 46 marcos para actualizarlos rápido
widgets_marcos = []


# ==========================================================
# LÓGICA DE MEMORIA Y ARCHIVO DE SUSPENDIDOS
# ==========================================================
def obtener_marcos_libres():
    # Devuelve una lista con los índices de los marcos que están en None (0 al 40)
    return [i for i in range(TOTAL_MARCOS) if memoria[i] is None]


def dividir_en_paginas(tamano):
    # Divide el tamaño del proceso en bloques de máximo 5 unidades
    paginas = []
    restante = tamano
    while restante > 0:
        ocupado = min(TAM_MARCO, restante)
        paginas.append(ocupado)
        restante -= ocupado
    return paginas


def asignar_memoria(proceso):
    libres = obtener_marcos_libres()
    paginas = proceso["paginas"]
    if len(libres) < len(paginas):
        return False

    tabla_paginas = []
    for num_pag, bytes_ocupados in enumerate(paginas):
        marco_asignado = libres[num_pag]
        memoria[marco_asignado] = {
            "estado": "LISTO",
            "id": proceso["id"],
            "pagina": num_pag,
            "ocupado": bytes_ocupados,
        }
        tabla_paginas.append({
            "pagina": num_pag,
            "marco": marco_asignado,
            "ocupado": bytes_ocupados,
        })

    proceso["tabla_paginas"] = tabla_paginas
    return True


def actualizar_estado_memoria(proceso, nuevo_estado):
    # Cambia el color/estado de todos los marcos que pertenecen a este proceso
    for entrada in proceso["tabla_paginas"]:
        marco = entrada["marco"]
        if memoria[marco] is not None:
            memoria[marco]["estado"] = nuevo_estado


def liberar_memoria(proceso):
    # Deja en None (libres) todos los marcos que ocupaba el proceso
    for entrada in proceso["tabla_paginas"]:
        marco = entrada["marco"]
        memoria[marco] = None
    proceso["tabla_paginas"] = []


def actualizar_archivo_suspendidos():
    # Guarda en disco (archivo txt) los datos de los procesos actualmente suspendidos
    with open(ARCHIVO_SUSPENDIDOS, "w", encoding="utf-8") as f:
        f.write("=== PROCESOS SUSPENDIDOS EN DISCO ===\n")
        if not cola_suspendidos:
            f.write("No hay procesos suspendidos.\n")
        else:
            f.write(f"{'ID':<6}{'Tam':<6}{'Pags':<6}{'Ope':<14}{'TME':<6}{'TT':<6}{'TR':<6}\n")
            f.write("-" * 54 + "\n")
            for p in cola_suspendidos:
                f.write(
                    f"{p['id']:<6}{p['tamano']:<6}{len(p['paginas']):<6}"
                    f"{p['operacion']:<14}{p['tme']:<6}{p['tt']:<6}{p['tr']:<6}\n"
                )


# ==========================================================
# LÓGICA DE PROCESOS Y PLANIFICADOR RR
# ==========================================================
def crear_proceso_aleatorio():
    global contador_id
    operadores = ["+", "-", "*", "/", "%"]
    op = random.choice(operadores)
    n1 = random.randint(1, 99)
    if op in ["/", "%"]:
        n2 = random.randint(1, 99)
    else:
        n2 = random.randint(0, 99)

    if op == "+":
        res = n1 + n2
    elif op == "-":
        res = n1 - n2
    elif op == "*":
        res = n1 * n2
    elif op == "/":
        res = round(n1 / n2, 2)
    elif op == "%":
        res = n1 % n2

    tme = random.randint(6, 20)
    tamano = random.randint(6, 26)
    paginas = dividir_en_paginas(tamano)

    p = {
        "id": contador_id,
        "tme": tme,
        "tamano": tamano,
        "paginas": paginas,
        "tabla_paginas": [],
        "operacion": f"{n1} {op} {n2}",
        "resultado_esperado": res,
        "resultado_final": None,
        "tt": 0,
        "tr": tme,
        "tiempo_bloqueado": 0,
        "llegada": None,
        "finalizacion": None,
        "retorno": None,
        "respuesta": None,
        "espera": None,
        "respondido": False,
    }
    contador_id += 1
    return p


def procesos_en_memoria():
    en_ejecucion = 1 if proceso_ejecucion else 0
    return len(cola_listos) + en_ejecucion + len(cola_bloqueados)


def admitir_nuevos():
    while cola_nuevos:
        siguiente = cola_nuevos[0]
        if asignar_memoria(siguiente):
            p = cola_nuevos.pop(0)
            p["llegada"] = reloj_global
            cola_listos.append(p)
        else:
            break


def despachar_proceso():
    global proceso_ejecucion, quantum_transcurrido
    if proceso_ejecucion is None and cola_listos:
        proceso_ejecucion = cola_listos.pop(0)
        quantum_transcurrido = 0
        actualizar_estado_memoria(proceso_ejecucion, "EJECUCION")
        if not proceso_ejecucion["respondido"]:
            proceso_ejecucion["respuesta"] = (
                reloj_global - proceso_ejecucion["llegada"]
            )
            proceso_ejecucion["respondido"] = True


def terminar_proceso(p, error=False):
    p["finalizacion"] = reloj_global
    p["retorno"] = p["finalizacion"] - p["llegada"]
    p["espera"] = p["retorno"] - p["tt"]
    if error:
        p["resultado_final"] = "ERROR"
    else:
        p["resultado_final"] = p["resultado_esperado"]
    liberar_memoria(p)
    procesos_terminados.append(p)


# ==========================================================
# INTERFAZ INICIAL
# ==========================================================
def iniciar_captura():
    global simulacion_activa, reloj_global, contador_id, quantum_global
    try:
        total_iniciales = int(numProcesos.get())
        q_ingresado = int(entrada_quantum.get())
        if total_iniciales <= 0 or q_ingresado <= 0:
            raise ValueError

        quantum_global = q_ingresado
        frame_inicio.pack_forget()
        reloj_global = 0
        contador_id = 1
        actualizar_archivo_suspendidos()

        for _ in range(total_iniciales):
            cola_nuevos.append(crear_proceso_aleatorio())

        admitir_nuevos()
        despachar_proceso()

        frame_simulador.pack(fill="both", expand=True)
        ventana.focus_set()
        simulacion_activa = True
        actualizar_pantalla()
        tic_reloj()
    except ValueError:
        messagebox.showerror(
            "Error", "Ingresa números válidos mayores a 0 en ambos campos."
        )


tk.Label(
    frame_inicio, text="Ingresa el número total de procesos:", font=("Arial", 12)
).pack(pady=(20, 5))
numProcesos = tk.Entry(frame_inicio, font=("Arial", 12))
numProcesos.pack(pady=5)

tk.Label(
    frame_inicio, text="Ingresa el valor del Quantum:", font=("Arial", 12)
).pack(pady=(15, 5))
entrada_quantum = tk.Entry(frame_inicio, font=("Arial", 12))
entrada_quantum.pack(pady=5)

tk.Button(
    frame_inicio,
    text="Comenzar Paginación con Suspendidos",
    command=iniciar_captura,
    bg="lightblue",
    font=("Arial", 12, "bold"),
).pack(pady=25)

frame_inicio.pack(pady=100)


# ==========================================================
# INTERFAZ DEL SIMULADOR
# ==========================================================
frame_simulador.columnconfigure(0, weight=1)
frame_simulador.columnconfigure(1, weight=1)
frame_simulador.columnconfigure(2, weight=1)
frame_simulador.columnconfigure(3, weight=2)

# Encabezado de Nuevos, Suspendidos y Quantum
lbl_pendientes = tk.Label(
    frame_simulador,
    text="Nuevos: 0 | Quantum: 0",
    font=("Consolas", 11, "bold"),
    justify="left",
)
lbl_pendientes.grid(row=0, column=0, columnspan=4, pady=8, sticky="w", padx=15)

# Columna 0: Listos y Bloqueados
frame_col0 = tk.Frame(frame_simulador)
frame_col0.grid(row=1, column=0, sticky="nw", padx=10)

lbl_cola_listos = tk.Label(
    frame_col0, text="Cola de Listos\nID   TME  TT", font=("Consolas", 11), justify="left"
)
lbl_cola_listos.pack(anchor="w", pady=(0, 15))

lbl_cola_bloqueados = tk.Label(
    frame_col0,
    text="Cola de Bloqueados\nID   TTB",
    font=("Consolas", 11),
    justify="left",
    fg="purple",
)
lbl_cola_bloqueados.pack(anchor="w")

# Columna 1: Ejecución
frame_col1 = tk.Frame(frame_simulador)
frame_col1.grid(row=1, column=1, sticky="nw", padx=10)

lbl_proceso_actual = tk.Label(
    frame_col1, text="Ejecución\n...", font=("Consolas", 11), fg="red", justify="left"
)
lbl_proceso_actual.pack(anchor="w")

# Columna 2: Terminados
frame_col2 = tk.Frame(frame_simulador)
frame_col2.grid(row=1, column=2, sticky="nw", padx=10)

lbl_terminados = tk.Label(
    frame_col2, text="Terminados\nID  Ope         Res.", font=("Consolas", 11), justify="left"
)
lbl_terminados.pack(anchor="w")

# Columna 3: Tabla Visual de Memoria
frame_memoria = tk.LabelFrame(
    frame_simulador,
    text=" Memoria (46 Marcos de 5) | Azul: Listo | Morado: Bloq | Rojo: Ejec | Negro: SO ",
    font=("Arial", 9, "bold"),
)
frame_memoria.grid(row=1, column=3, sticky="ne", padx=10)

for fila in range(23):
    for par in range(2):
        num_marco = fila * 2 + par
        col_base = par * 2
        lbl_num = tk.Label(
            frame_memoria, text=f"{num_marco:02d}", font=("Consolas", 9, "bold"), width=3
        )
        lbl_num.grid(row=fila, column=col_base, padx=(4, 2), pady=1)

        # Canvas de 110px de ancho para dibujar la barra proporcional (cada unidad = 22px)
        canvas = tk.Canvas(
            frame_memoria,
            width=110,
            height=16,
            bg="white",
            highlightthickness=1,
            highlightbackground="#999999",
        )
        canvas.grid(row=fila, column=col_base + 1, padx=(0, 8), pady=1)

        rect_id = canvas.create_rectangle(0, 0, 0, 16, fill="white", width=0)
        txt_id = canvas.create_text(55, 8, text="Libre", font=("Consolas", 8))
        widgets_marcos.append((canvas, rect_id, txt_id))

# Fila 2 y 3: Reloj y Leyenda de Teclas
lbl_reloj = tk.Label(
    frame_simulador, text="Contador Global: 0", font=("Consolas", 13, "bold"), fg="red"
)
lbl_reloj.grid(row=2, column=0, columnspan=4, pady=5, sticky="w", padx=15)

lbl_controles = tk.Label(
    frame_simulador,
    text="Controles: [E] Interrupción E/S | [W] Error | [P] Pausa | [C] Continuar | [N] Nuevo | [B] BCP | [T] Tabla Páginas | [S] Suspender | [R] Regresar",
    font=("Arial", 9, "bold"),
)
lbl_controles.grid(row=3, column=0, columnspan=4, pady=5, sticky="w", padx=15)


# ==========================================================
# MANEJO DE EVENTOS DEL TECLADO
# ==========================================================
def cerrar_popups_y_reanudar():
    global pausado
    for v in ventanas_emergentes:
        if v.winfo_exists():
            v.destroy()
    ventanas_emergentes.clear()
    pausado = False
    ventana.focus_set()


def responder_tecla(event):
    global pausado, proceso_ejecucion, quantum_transcurrido
    if not simulacion_activa:
        return

    tecla = event.char.upper()

    if tecla == "P":
        pausado = True
    elif tecla == "C" and pausado:
        cerrar_popups_y_reanudar()
    elif tecla == "N" and not pausado:
        cola_nuevos.append(crear_proceso_aleatorio())
        admitir_nuevos()
        despachar_proceso()
        actualizar_pantalla()
    elif tecla == "B" and not pausado:
        pausado = True
        mostrar_tabla_bcp_popup()
    elif tecla == "T" and not pausado:
        pausado = True
        mostrar_tabla_paginas_popup()
    elif tecla == "S" and not pausado:
        # Suspender el primer proceso de la cola de bloqueados
        if cola_bloqueados:
            proc_susp = cola_bloqueados.pop(0)
            proc_susp["tiempo_bloqueado"] = 0
            liberar_memoria(proc_susp)
            cola_suspendidos.append(proc_susp)
            actualizar_archivo_suspendidos()
            # Al liberar marcos, revisamos si entra alguien de Nuevos
            admitir_nuevos()
            despachar_proceso()
            actualizar_pantalla()
    elif tecla == "R" and not pausado:
        # Regresar el primer proceso de la cola de suspendidos si cabe en memoria
        if cola_suspendidos:
            proc_reg = cola_suspendidos[0]
            if asignar_memoria(proc_reg):
                cola_suspendidos.pop(0)
                cola_listos.append(proc_reg)
                actualizar_archivo_suspendidos()
                despachar_proceso()
                actualizar_pantalla()
    elif not pausado and proceso_ejecucion:
        if tecla == "E":
            proceso_ejecucion["tiempo_bloqueado"] = 0
            actualizar_estado_memoria(proceso_ejecucion, "BLOQUEADO")
            cola_bloqueados.append(proceso_ejecucion)
            proceso_ejecucion = None
            quantum_transcurrido = 0
            despachar_proceso()
            actualizar_pantalla()
        elif tecla == "W":
            terminar_proceso(proceso_ejecucion, error=True)
            proceso_ejecucion = None
            quantum_transcurrido = 0
            admitir_nuevos()
            despachar_proceso()
            actualizar_pantalla()


ventana.bind("<Key>", responder_tecla)


# ==========================================================
# LÓGICA DEL RELOJ Y SIMULACIÓN (RR)
# ==========================================================
def tic_reloj():
    global reloj_global, proceso_ejecucion, simulacion_activa, quantum_transcurrido

    # No termina hasta que Nuevos, Memoria y Suspendidos estén vacíos
    if len(cola_nuevos) == 0 and procesos_en_memoria() == 0 and len(cola_suspendidos) == 0:
        simulacion_activa = False
        mostrar_tabla_final()
        return

    if not pausado:
        reloj_global += 1

        for p in list(cola_bloqueados):
            p["tiempo_bloqueado"] += 1
            if p["tiempo_bloqueado"] >= 8:
                p["tiempo_bloqueado"] = 0
                cola_bloqueados.remove(p)
                actualizar_estado_memoria(p, "LISTO")
                cola_listos.append(p)

        if proceso_ejecucion:
            proceso_ejecucion["tt"] += 1
            proceso_ejecucion["tr"] -= 1
            quantum_transcurrido += 1

            # El proceso terminó su tiempo total
            if proceso_ejecucion["tr"] <= 0:
                terminar_proceso(proceso_ejecucion, error=False)
                proceso_ejecucion = None
                quantum_transcurrido = 0
            # El proceso agotó su Quantum
            elif quantum_transcurrido >= quantum_global:
                actualizar_estado_memoria(proceso_ejecucion, "LISTO")
                cola_listos.append(proceso_ejecucion)
                proceso_ejecucion = None
                quantum_transcurrido = 0

        admitir_nuevos()
        despachar_proceso()
        actualizar_pantalla()

    ventana.after(1000, tic_reloj)


def actualizar_pantalla():
    if not simulacion_activa:
        return

    # Info de Nuevos
    info_proximo = "Próx. Nuevo: Ninguno"
    if cola_nuevos:
        prox = cola_nuevos[0]
        marcos_req = len(prox["paginas"])
        info_proximo = f"Próx. Nuevo -> ID: {prox['id']} Tam: {prox['tamano']} ({marcos_req} marcos)"

    # Info de Suspendidos (Requerimiento 3)
    info_susp = "Próx. Regresar: Ninguno"
    if cola_suspendidos:
        prox_s = cola_suspendidos[0]
        marcos_req_s = len(prox_s["paginas"])
        info_susp = f"Próx. Regresar -> ID: {prox_s['id']} Tam: {prox_s['tamano']} ({marcos_req_s} marcos)"

    linea1 = f"Nuevos: {len(cola_nuevos)} ({info_proximo}) | Quantum: {quantum_global} | Marcos Libres: {len(obtener_marcos_libres())}"
    linea2 = f"Suspendidos: {len(cola_suspendidos)} ({info_susp})"
    lbl_pendientes.config(text=f"{linea1}\n{linea2}")

    lbl_reloj.config(text=f"Contador Global: {reloj_global}")

    # Cola de Listos
    txt_listos = "Cola de Listos\n"
    txt_listos += f"{'ID':<5}{'TME':<5}{'TT':<5}\n"
    for p in cola_listos:
        txt_listos += f"{p['id']:<5}{p['tme']:<5}{p['tt']:<5}\n"
    lbl_cola_listos.config(text=txt_listos)

    # Cola de Bloqueados
    txt_bloq = "Cola de Bloqueados\n"
    txt_bloq += f"{'ID':<5}{'TTB':<5}\n"
    for p in cola_bloqueados:
        txt_bloq += f"{p['id']:<5}{p['tiempo_bloqueado']:<5}\n"
    lbl_cola_bloqueados.config(text=txt_bloq)

    # Proceso en Ejecución
    if proceso_ejecucion:
        txt_proc = "Ejecución\n"
        txt_proc += f"ID: {proceso_ejecucion['id']}\n"
        txt_proc += (
            f"Tamaño: {proceso_ejecucion['tamano']} ({len(proceso_ejecucion['paginas'])} págs)\n"
        )
        txt_proc += f"Ope: {proceso_ejecucion['operacion']}\n"
        txt_proc += f"TME: {proceso_ejecucion['tme']}\n"
        txt_proc += f"TT: {proceso_ejecucion['tt']}\n"
        txt_proc += f"TR: {proceso_ejecucion['tr']}\n"
        txt_proc += f"Q: {quantum_transcurrido} / {quantum_global}\n"
        lbl_proceso_actual.config(text=txt_proc)
    else:
        lbl_proceso_actual.config(text="Ejecución\n(Vacío)")

    # Terminados
    txt_term = "Terminados\n"
    txt_term += f"{'ID':<4}{'Ope':<12}{'Res.':<10}\n"
    for p in procesos_terminados:
        res_str = str(p["resultado_final"])
        txt_term += f"{p['id']:<4}{p['operacion']:<12}{res_str:<10}\n"
    lbl_terminados.config(text=txt_term)

    # Actualizar los 46 Marcos visuales proporcionalmente
    colores_estado = {
        "LISTO": ("#3b82f6", "white"),      # Azul
        "BLOQUEADO": ("#9333ea", "white"),  # Morado
        "EJECUCION": ("#ef4444", "white"),  # Rojo
        "SO": ("black", "white"),           # Negro
    }

    for i in range(TOTAL_MARCOS):
        canvas, rect_id, txt_id = widgets_marcos[i]
        info = memoria[i]
        if info is None:
            canvas.coords(rect_id, 0, 0, 0, 16)
            canvas.itemconfig(rect_id, fill="white")
            canvas.itemconfig(txt_id, text="Libre", fill="#666666")
        else:
            estado = info["estado"]
            ocupado = info["ocupado"]
            ancho_px = int((ocupado / TAM_MARCO) * 110)  # Proporcional a 5
            color_fondo, color_texto = colores_estado[estado]
            etiqueta = "SO (5/5)" if estado == "SO" else f"P{info['id']} ({ocupado}/5)"

            canvas.coords(rect_id, 0, 0, ancho_px, 16)
            canvas.itemconfig(rect_id, fill=color_fondo)

            # Si el bloque es muy angosto (1/5 o 2/5), ponemos texto negro para que se lea bien
            if ocupado <= 2 and estado != "SO":
                color_texto = "black"
            canvas.itemconfig(txt_id, text=etiqueta, fill=color_texto)


# ==========================================================
# VENTANAS DE TABLAS (BCP Y TABLA DE PÁGINAS)
# ==========================================================
def mostrar_tabla_paginas_popup():
    v_pag = tk.Toplevel(ventana)
    v_pag.title("Tabla de Páginas (Presiona 'C' para continuar)")
    v_pag.geometry("600x500")
    v_pag.configure(bg="white")
    v_pag.bind("<Key>", responder_tecla)
    ventanas_emergentes.append(v_pag)

    txt_box = tk.Text(v_pag, font=("Consolas", 11), bg="white", fg="black")
    txt_box.pack(fill="both", expand=True, padx=15, pady=15)

    libres = obtener_marcos_libres()
    txt_box.insert(tk.END, "=== TABLA DE PÁGINAS POR PROCESO EN MEMORIA ===\n\n")

    en_mem = []
    if proceso_ejecucion:
        en_mem.append(("Ejecución", proceso_ejecucion))
    for p in cola_listos:
        en_mem.append(("Listo", p))
    for p in cola_bloqueados:
        en_mem.append(("Bloqueado", p))

    if not en_mem:
        txt_box.insert(tk.END, "No hay procesos de usuario en memoria actualmente.\n\n")
    else:
        for estado_str, p in sorted(en_mem, key=lambda x: x[1]["id"]):
            txt_box.insert(
                tk.END,
                f"Proceso {p['id']} | Tamaño: {p['tamano']} | Estado: {estado_str}\n",
            )
            txt_box.insert(tk.END, f"  {'Página':<10}{'Marco':<10}{'Ocupado':<10}\n")
            txt_box.insert(tk.END, "  " + "-" * 28 + "\n")
            for entrada in p["tabla_paginas"]:
                txt_box.insert(
                    tk.END,
                    f"  {entrada['pagina']:<10}{entrada['marco']:<10}{entrada['ocupado']}/5\n",
                )
            txt_box.insert(tk.END, "\n")

    txt_box.insert(tk.END, "=== MARCOS LIBRES ===\n")
    txt_box.insert(tk.END, f"Total libres: {len(libres)} de 41 disponibles\n")
    txt_box.insert(tk.END, f"Números de marco: {libres}\n")
    txt_box.config(state=tk.DISABLED)


def formatear_proceso_bcp(p):
    res_str = "N/A"
    if p in cola_nuevos:
        estado = "Nuevo"
    elif p in cola_listos:
        estado = "Listo"
    elif p == proceso_ejecucion:
        estado = "Ejecución"
    elif p in cola_bloqueados:
        estado = f"Bloqueado ({8 - p['tiempo_bloqueado']}s)"
    elif p in cola_suspendidos:
        estado = "Suspendido"
    else:
        estado = "Term. Normal" if p["resultado_final"] != "ERROR" else "Term. Error"
        res_str = str(p["resultado_final"])

    lleg = p["llegada"] if p["llegada"] is not None else "N/A"
    fin = p["finalizacion"] if p["finalizacion"] is not None else "N/A"
    ret = p["retorno"] if p["retorno"] is not None else "N/A"
    resp = p["respuesta"] if p["respuesta"] is not None else "N/A"
    tr = p["tr"]
    serv = p["tt"]

    if p in cola_nuevos:
        esp = "N/A"
        serv = "N/A"
    elif p in procesos_terminados:
        esp = p["espera"]
    else:
        esp = (reloj_global - p["llegada"]) - p["tt"]

    return (
        f"{p['id']:<4}{estado:<18}{p['tamano']:<5}{p['operacion']:<12}{res_str:<8}"
        f"{p['tme']:<5}{str(lleg):<6}{str(fin):<6}{str(ret):<6}{str(resp):<6}"
        f"{str(esp):<6}{str(serv):<6}{str(tr):<6}\n"
    )


def mostrar_tabla_bcp_popup():
    v_bcp = tk.Toplevel(ventana)
    v_bcp.title("Tabla BCP (Presiona 'C' para continuar)")
    v_bcp.geometry("1150x450")
    v_bcp.configure(bg="white")
    v_bcp.bind("<Key>", responder_tecla)
    ventanas_emergentes.append(v_bcp)

    txt_box = tk.Text(v_bcp, font=("Consolas", 11), bg="white", fg="black")
    txt_box.pack(fill="both", expand=True, padx=10, pady=10)

    header = (
        f"{'ID':<4}{'Estado':<18}{'Tam':<5}{'Ope':<12}{'Res':<8}{'TME':<5}"
        f"{'Lleg':<6}{'Fin':<6}{'Ret':<6}{'Resp':<6}{'Esp':<6}{'Serv':<6}{'TR':<6}\n"
    )
    header += "-" * 110 + "\n"
    txt_box.insert(tk.END, header)

    todos = cola_nuevos + cola_listos + cola_bloqueados + cola_suspendidos + procesos_terminados
    if proceso_ejecucion:
        todos.append(proceso_ejecucion)

    for p in sorted(todos, key=lambda x: x["id"]):
        txt_box.insert(tk.END, formatear_proceso_bcp(p))

    txt_box.config(state=tk.DISABLED)


def mostrar_tabla_final():
    frame_simulador.pack_forget()
    frame_tabla = tk.Frame(ventana, bg="white")
    frame_tabla.pack(fill="both", expand=True, padx=20, pady=20)

    tk.Label(
        frame_tabla,
        text="SIMULACIÓN CONCLUIDA - BCP FINAL",
        font=("Arial", 16, "bold"),
        bg="white",
    ).pack(pady=10)

    txt_box = tk.Text(frame_tabla, font=("Consolas", 11), bg="white", fg="black")
    txt_box.pack(fill="both", expand=True)

    header = (
        f"{'ID':<4}{'Estado':<18}{'Tam':<5}{'Ope':<12}{'Res':<8}{'TME':<5}"
        f"{'Lleg':<6}{'Fin':<6}{'Ret':<6}{'Resp':<6}{'Esp':<6}{'Serv':<6}{'TR':<6}\n"
    )
    header += "-" * 110 + "\n"
    txt_box.insert(tk.END, header)

    for p in sorted(procesos_terminados, key=lambda x: x["id"]):
        txt_box.insert(tk.END, formatear_proceso_bcp(p))

    txt_box.config(state=tk.DISABLED)


ventana.mainloop()