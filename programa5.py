import tkinter as tk
from tkinter import messagebox
import random

# ==========================================
# VARIABLES GLOBALES Y ESTADO DEL SISTEMA
# ==========================================
cola_nuevos = []
cola_listos = []
cola_bloqueados = []
proceso_ejecucion = None
procesos_terminados = [] 

contador_id = 1 
reloj_global = 0

# --- NUEVAS VARIABLES PARA ROUND ROBIN ---
quantum_global = 0
quantum_transcurrido = 0
# -----------------------------------------

pausado = False
simulacion_activa = False

ventana = tk.Tk()
ventana.geometry("1050x650") # Un poco más ancho para que quepa todo el texto
ventana.title("Simulador de Procesos: Algoritmo Round-Robin (RR)")

frame_inicio = tk.Frame(ventana)
frame_simulador = tk.Frame(ventana)

# ==========================================
# LÓGICA DE PROCESOS Y MEMORIA
# ==========================================
def crear_proceso_aleatorio():
    global contador_id
    operadores = ['+', '-', '*', '/', '%']
    op = random.choice(operadores)
    n1 = random.randint(1, 99)
    
    if op in ['/', '%']:
        n2 = random.randint(1, 99)
    else:
        n2 = random.randint(0, 99)

    if op == '+': res = n1 + n2
    elif op == '-': res = n1 - n2
    elif op == '*': res = n1 * n2
    elif op == '/': res = round(n1 / n2, 2)
    elif op == '%': res = n1 % n2

    tme = random.randint(5, 20)

    p = {
        "id": contador_id,
        "tme": tme,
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
        "respondido": False 
    }
    contador_id += 1
    return p

def procesos_en_memoria():
    en_ejecucion = 1 if proceso_ejecucion else 0
    return len(cola_listos) + en_ejecucion + len(cola_bloqueados)

def admitir_nuevos():
    while procesos_en_memoria() < 5 and cola_nuevos:
        p = cola_nuevos.pop(0)
        p["llegada"] = reloj_global
        cola_listos.append(p)

def despachar_proceso():
    global proceso_ejecucion, quantum_transcurrido
    if proceso_ejecucion is None and cola_listos:
        proceso_ejecucion = cola_listos.pop(0)
        quantum_transcurrido = 0 # REINICIAMOS EL QUANTUM AL SUBIR A CPU
        
        if not proceso_ejecucion["respondido"]:
            proceso_ejecucion["respuesta"] = reloj_global - proceso_ejecucion["llegada"]
            proceso_ejecucion["respondido"] = True

def terminar_proceso(p, error=False):
    p["finalizacion"] = reloj_global
    p["retorno"] = p["finalizacion"] - p["llegada"]
    p["espera"] = p["retorno"] - p["tt"]  
    
    if error:
        p["resultado_final"] = "ERROR"
    else:
        p["resultado_final"] = p["resultado_esperado"]
        
    procesos_terminados.append(p)

# ==========================================
# INTERFAZ INICIAL
# ==========================================
def iniciar_captura():
    global simulacion_activa, reloj_global, contador_id, quantum_global
    try:
        total_iniciales = int(numProcesos.get())
        q_ingresado = int(entrada_quantum.get()) # CAPTURAMOS EL QUANTUM
        
        if total_iniciales <= 0 or q_ingresado <= 0:
            raise ValueError
            
        quantum_global = q_ingresado
        frame_inicio.pack_forget()
        reloj_global = 0
        contador_id = 1
        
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
        messagebox.showerror("Error", "Ingresa números válidos mayores a 0 en ambos campos.")

tk.Label(frame_inicio, text="Ingresa el número total de procesos:", font=("Arial", 12)).pack(pady=(20, 5))
numProcesos = tk.Entry(frame_inicio, font=("Arial", 12))
numProcesos.pack(pady=5)

# --- NUEVO INPUT PARA QUANTUM ---
tk.Label(frame_inicio, text="Ingresa el valor del Quantum:", font=("Arial", 12)).pack(pady=(15, 5))
entrada_quantum = tk.Entry(frame_inicio, font=("Arial", 12))
entrada_quantum.pack(pady=5)

tk.Button(frame_inicio, text="Comenzar Round-Robin", command=iniciar_captura, bg="lightblue", font=("Arial", 12, "bold")).pack(pady=25)
frame_inicio.pack(pady=100) 

# ==========================================
# INTERFAZ DEL SIMULADOR 
# ==========================================
frame_simulador.columnconfigure(0, weight=1)
frame_simulador.columnconfigure(1, weight=1)
frame_simulador.columnconfigure(2, weight=1)

lbl_pendientes = tk.Label(frame_simulador, text="Procesos Nuevos: 0 | Quantum: 0", font=("Consolas", 14, "bold"))
lbl_pendientes.grid(row=0, column=0, columnspan=3, pady=10, sticky="w", padx=20)

frame_col1 = tk.Frame(frame_simulador)
frame_col1.grid(row=1, column=0, sticky="nw", padx=20)
# REQ: Cola de listos muestra TT (Tiempo Transcurrido) en lugar de TR
lbl_cola_listos = tk.Label(frame_col1, text="Cola de Listos\nID   TME  TT", font=("Consolas", 12), justify="left")
lbl_cola_listos.pack(anchor="w", pady=(0, 15))

lbl_cola_bloqueados = tk.Label(frame_col1, text="Cola de Bloqueados\nID   TTB", font=("Consolas", 12), justify="left", fg="purple")
lbl_cola_bloqueados.pack(anchor="w")

frame_col2 = tk.Frame(frame_simulador)
frame_col2.grid(row=1, column=1, sticky="nw", padx=20)
lbl_proceso_actual = tk.Label(frame_col2, text="Ejecución\n...", font=("Consolas", 12), fg="blue", justify="left")
lbl_proceso_actual.pack(anchor="w")

frame_col3 = tk.Frame(frame_simulador)
frame_col3.grid(row=1, column=2, sticky="nw", padx=20)
lbl_terminados = tk.Label(frame_col3, text="Terminados\nID   Ope       Res.", font=("Consolas", 12), justify="left")
lbl_terminados.pack(anchor="w")

lbl_reloj = tk.Label(frame_simulador, text="Contador: 0", font=("Consolas", 14, "bold"), fg="red")
lbl_reloj.grid(row=2, column=0, columnspan=3, pady=10, sticky="w", padx=20)

lbl_controles = tk.Label(frame_simulador, text="Controles: [E] Int | [W] Error | [P] Pausa | [C] Cont | [N] Nuevo | [B] BCP", font=("Arial", 10, "bold"))
lbl_controles.grid(row=3, column=0, columnspan=3, pady=5, sticky="w", padx=20)


# ==========================================
# MANEJO DE EVENTOS DEL TECLADO
# ==========================================
def responder_tecla(event):
    global pausado, proceso_ejecucion, quantum_transcurrido

    if not simulacion_activa: return
    tecla = event.char.upper()

    if tecla == 'P':
        pausado = True
    elif tecla == 'C' and pausado:
        pausado = False
    elif tecla == 'N' and not pausado:
        cola_nuevos.append(crear_proceso_aleatorio())
        admitir_nuevos()
        actualizar_pantalla()
    elif tecla == 'B':
        pausado = True
        mostrar_tabla_bcp_popup()
    elif not pausado and proceso_ejecucion:
        if tecla == 'E':
            proceso_ejecucion["tiempo_bloqueado"] = 0
            cola_bloqueados.append(proceso_ejecucion)
            proceso_ejecucion = None
            quantum_transcurrido = 0 # RESET DEL QUANTUM POR INTERRUPCIÓN
            admitir_nuevos()
            despachar_proceso()
            actualizar_pantalla()
        elif tecla == 'W':
            terminar_proceso(proceso_ejecucion, error=True)
            proceso_ejecucion = None
            quantum_transcurrido = 0 # RESET DEL QUANTUM POR ERROR
            admitir_nuevos()
            despachar_proceso()
            actualizar_pantalla()

ventana.bind("<Key>", responder_tecla)

# ==========================================
# LÓGICA DEL RELOJ Y SIMULACIÓN (RR)
# ==========================================
def tic_reloj():
    global reloj_global, proceso_ejecucion, simulacion_activa, quantum_transcurrido

    if len(cola_nuevos) == 0 and procesos_en_memoria() == 0:
        simulacion_activa = False
        mostrar_tabla_final()
        return

    if not pausado:
        reloj_global += 1
        
        # 1. Avanzamos el tiempo de los bloqueados
        for p in list(cola_bloqueados):
            p["tiempo_bloqueado"] += 1
            if p["tiempo_bloqueado"] >= 8:
                p["tiempo_bloqueado"] = 0
                cola_bloqueados.remove(p)
                cola_listos.append(p) # Regresan a la cola de listos

        # 2. Atendemos al proceso en el CPU
        if proceso_ejecucion:
            proceso_ejecucion["tt"] += 1
            proceso_ejecucion["tr"] -= 1
            quantum_transcurrido += 1 # AVANZAMOS EL QUANTUM

            # CASO A: El proceso terminó su tiempo total
            if proceso_ejecucion["tr"] <= 0:
                terminar_proceso(proceso_ejecucion, error=False)
                proceso_ejecucion = None
                quantum_transcurrido = 0 # Reseteamos quantum para el siguiente
            
            # CASO B: El proceso agotó su Quantum pero aún no termina
            elif quantum_transcurrido >= quantum_global:
                cola_listos.append(proceso_ejecucion) # Pasa al final de la fila
                proceso_ejecucion = None
                quantum_transcurrido = 0 # Reseteamos quantum para el siguiente

        # 3. Metemos nuevos a memoria y asignamos CPU
        admitir_nuevos()
        despachar_proceso()
        actualizar_pantalla()

    ventana.after(1000, tic_reloj)

def actualizar_pantalla():
    if not simulacion_activa: return

    lbl_pendientes.config(text=f"Procesos Nuevos: {len(cola_nuevos)} | Quantum: {quantum_global}")
    lbl_reloj.config(text=f"Contador: {reloj_global}")

    # REQ: Cola de Listos muestra TT en lugar de TR
    txt_listos = "Cola de Listos\n"
    txt_listos += f"{'ID':<5}{'TME':<5}{'TT':<5}\n"
    for p in cola_listos:
        txt_listos += f"{p['id']:<5}{p['tme']:<5}{p['tt']:<5}\n"
    lbl_cola_listos.config(text=txt_listos)

    txt_bloq = "Cola de Bloqueados\n"
    txt_bloq += f"{'ID':<5}{'TTB':<5}\n"
    for p in cola_bloqueados:
        txt_bloq += f"{p['id']:<5}{p['tiempo_bloqueado']:<5}\n"
    lbl_cola_bloqueados.config(text=txt_bloq)

    # REQ: Mostrar Tiempo Transcurrido del Quantum
    if proceso_ejecucion:
        txt_proc = "Ejecución\n"
        txt_proc += f"ID:  {proceso_ejecucion['id']}\n"
        txt_proc += f"Ope: {proceso_ejecucion['operacion']}\n"
        txt_proc += f"TME: {proceso_ejecucion['tme']}\n"
        txt_proc += f"TT:  {proceso_ejecucion['tt']}\n"
        txt_proc += f"TR:  {proceso_ejecucion['tr']}\n"
        txt_proc += f"Q:   {quantum_transcurrido} / {quantum_global}\n"
        lbl_proceso_actual.config(text=txt_proc)
    else:
        lbl_proceso_actual.config(text="Ejecución\n(Vacío)")

    txt_term = "Terminados\n"
    txt_term += f"{'ID':<4}{'Ope':<12}{'Res.':<10}\n"
    for p in procesos_terminados:
        res_str = str(p['resultado_final'])
        txt_term += f"{p['id']:<4}{p['operacion']:<12}{res_str:<10}\n"
    lbl_terminados.config(text=txt_term)

# ==========================================
# VENTANAS DE TABLAS BCP
# ==========================================
def formatear_proceso_bcp(p):
    res_str = ""
    if p in cola_nuevos:
        estado = "Nuevo"
    elif p in cola_listos:
        estado = "Listo"
    elif p == proceso_ejecucion:
        estado = "Ejecución"
    elif p in cola_bloqueados:
        estado = f"Bloqueado ({8 - p['tiempo_bloqueado']}s)"
    else:
        estado = "Term. Normal" if p['resultado_final'] != "ERROR" else "Term. Error"
        res_str = str(p['resultado_final'])
    
    lleg = p['llegada'] if p['llegada'] is not None else "N/A"
    fin = p['finalizacion'] if p['finalizacion'] is not None else "N/A"
    ret = p['retorno'] if p['retorno'] is not None else "N/A"
    resp = p['respuesta'] if p['respuesta'] is not None else "N/A"
    
    tr = p['tr']
    serv = p['tt']
    
    if p in cola_nuevos:
        esp = "N/A"
        serv = "N/A"
    elif p in procesos_terminados:
        esp = p['espera']
    else:
        esp = reloj_global - p['llegada'] - p['tt']

    return f"{p['id']:<4}{estado:<18}{p['operacion']:<12}{res_str:<8}{p['tme']:<5}{str(lleg):<6}{str(fin):<6}{str(ret):<6}{str(resp):<6}{str(esp):<6}{str(serv):<6}{str(tr):<6}\n"

def mostrar_tabla_bcp_popup():
    v_bcp = tk.Toplevel(ventana)
    v_bcp.title("Tabla BCP (Presiona 'C' en la ventana principal para continuar)")
    v_bcp.geometry("1100x450")
    v_bcp.configure(bg="white") 
    
    txt_box = tk.Text(v_bcp, font=("Consolas", 11), bg="white", fg="black")
    txt_box.pack(fill="both", expand=True, padx=10, pady=10)
    
    header = f"{'ID':<4}{'Estado':<18}{'Ope':<12}{'Res':<8}{'TME':<5}{'Lleg':<6}{'Fin':<6}{'Ret':<6}{'Resp':<6}{'Esp':<6}{'Serv':<6}{'TR':<6}\n"
    header += "-" * 105 + "\n"
    txt_box.insert(tk.END, header)
    
    todos = cola_nuevos + cola_listos + cola_bloqueados + procesos_terminados
    if proceso_ejecucion: todos.append(proceso_ejecucion)
    
    for p in sorted(todos, key=lambda x: x['id']):
        txt_box.insert(tk.END, formatear_proceso_bcp(p))
    
    txt_box.config(state=tk.DISABLED) 

def mostrar_tabla_final():
    frame_simulador.pack_forget()
    frame_tabla = tk.Frame(ventana, bg="white")
    frame_tabla.pack(fill="both", expand=True, padx=20, pady=20)
    
    tk.Label(frame_tabla, text="SIMULACIÓN CONCLUIDA - BCP FINAL", font=("Arial", 16, "bold"), bg="white").pack(pady=10)
    
    txt_box = tk.Text(frame_tabla, font=("Consolas", 11), bg="white", fg="black")
    txt_box.pack(fill="both", expand=True)
    
    header = f"{'ID':<4}{'Estado':<18}{'Ope':<12}{'Res':<8}{'TME':<5}{'Lleg':<6}{'Fin':<6}{'Ret':<6}{'Resp':<6}{'Esp':<6}{'Serv':<6}\n"
    header += "-" * 100 + "\n"
    txt_box.insert(tk.END, header)
    
    for p in sorted(procesos_terminados, key=lambda x: x['id']):
        txt_box.insert(tk.END, formatear_proceso_bcp(p))
        
    txt_box.config(state=tk.DISABLED)

ventana.mainloop()