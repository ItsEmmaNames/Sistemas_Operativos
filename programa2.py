import tkinter as tk
from tkinter import messagebox
import random

lista_procesos = []
procesos_terminados = [] 
lotes = []

reloj_global = 0
lote_actual_idx = 0
pausado = False
simulacion_activa = False

ventana = tk.Tk()
ventana.geometry("800x600")
ventana.title("Simulador de Procesos por Lotes")

frame_inicio = tk.Frame(ventana)
frame_simulador = tk.Frame(ventana)

# Generación automática de información (Req. 2)
def generar_procesos_automaticos(total):
    procesos = []
    operadores = ['+', '-', '*', '/', '%']
    for i in range(1, total + 1):
        op = random.choice(operadores)
        n1 = random.randint(1, 99)
        
        # Validar división / residuo entre 0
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

        procesos.append({
            "id": i,
            "tme": tme,
            "operacion": f"{n1} {op} {n2}",
            "resultado": res,
            "tt": 0,
            "tr": tme
        })
    return procesos

def iniciar_captura():
    global total_procesos, lista_procesos, lotes, simulacion_activa
    try:
        total_procesos = int(numProcesos.get())
        if total_procesos <= 0:
            raise ValueError
            
        frame_inicio.pack_forget()
        
        # Generar datos automáticamente y agrupar en lotes de 5
        lista_procesos = generar_procesos_automaticos(total_procesos)
        lotes = [lista_procesos[i:i + 5] for i in range(0, len(lista_procesos), 5)]
        
        frame_simulador.pack(fill="both", expand=True)
        ventana.focus_set()
        simulacion_activa = True
        
        actualizar_pantalla()
        tic_reloj()
        
    except ValueError:
        messagebox.showerror("Error", "Ingresa un número mayor a 0.")

# ---- frame 1 ---
tk.Label(frame_inicio, text="Ingresa el número total de procesos:", font=("Arial", 14)).pack(pady=10)
numProcesos = tk.Entry(frame_inicio)
numProcesos.pack(pady=5)
tk.Button(frame_inicio, text="Comenzar", command=iniciar_captura, bg="pink", font=("Arial", 12, "bold")).pack(pady=15)

frame_inicio.pack(pady=100) 

# ---- frame simulador ----
frame_simulador.columnconfigure(0, weight=1)
frame_simulador.columnconfigure(1, weight=1)
frame_simulador.columnconfigure(2, weight=1)

# --- Lotes Pendientes ---
lbl_pendientes = tk.Label(frame_simulador, text="# Lotes Pendientes: 0", font=("Consolas", 14, "bold"))
lbl_pendientes.grid(row=0, column=0, columnspan=3, pady=10, sticky="w", padx=20)

# Columna 1: Lote Trabajado / Espera
frame_col1 = tk.Frame(frame_simulador)
frame_col1.grid(row=1, column=0, sticky="nw", padx=20)
lbl_lote_actual = tk.Label(frame_col1, text="Lote Trabajado\nID   TME  TT", font=("Consolas", 12), justify="left")
lbl_lote_actual.pack(anchor="w")

# Columna 2: Proceso en Ejecución
frame_col2 = tk.Frame(frame_simulador)
frame_col2.grid(row=1, column=1, sticky="nw", padx=20)
lbl_proceso_actual = tk.Label(frame_col2, text="Ejecución\n...", font=("Consolas", 12), fg="blue", justify="left")
lbl_proceso_actual.pack(anchor="w")

# Columna 3: Procesos Terminados
frame_col3 = tk.Frame(frame_simulador)
frame_col3.grid(row=1, column=2, sticky="nw", padx=20)
lbl_terminados = tk.Label(frame_col3, text="Terminados\nID   Ope       Res.   NL.", font=("Consolas", 12), justify="left")
lbl_terminados.pack(anchor="w")

# --- Contador Global y Leyenda de Teclas ---
lbl_reloj = tk.Label(frame_simulador, text="Contador: 0", font=("Consolas", 14, "bold"), fg="red")
lbl_reloj.grid(row=2, column=0, columnspan=3, pady=10, sticky="w", padx=20)

lbl_controles = tk.Label(frame_simulador, text="Controles: [E] Interrupcion E/S | [W] Error | [P] Pausa | [C] Continuar", font=("Arial", 10, "bold"))
lbl_controles.grid(row=3, column=0, columnspan=3, pady=5, sticky="w", padx=20)

# ==========================================
# MANEJO DE EVENTOS DEL TECLADO
# ==========================================
def responder_tecla(event):
    global pausado, lote_actual_idx

    if not simulacion_activa:
        return

    tecla = event.char.upper()

    if tecla == 'P':
        pausado = True
    elif tecla == 'C' and pausado:
        pausado = False
    elif not pausado and lote_actual_idx < len(lotes) and len(lotes[lote_actual_idx]) > 0:
        if tecla == 'E':
            # Interrupción E/S: Mueve al final de la cola del lote actual
            p_interrumpido = lotes[lote_actual_idx].pop(0)
            lotes[lote_actual_idx].append(p_interrumpido)
            actualizar_pantalla()

        elif tecla == 'W':
            # Error: Muestra ERROR y pasa a terminados
            p_error = lotes[lote_actual_idx].pop(0)
            p_error["resultado"] = "ERROR"
            p_error["nl"] = lote_actual_idx + 1
            procesos_terminados.append(p_error)
            avanzar_si_lote_vacio()
            actualizar_pantalla()

ventana.bind("<Key>", responder_tecla)

# ==========================================
# LÓGICA DEL RELOJ Y SIMULACIÓN
# ==========================================
def avanzar_si_lote_vacio():
    global lote_actual_idx
    while lote_actual_idx < len(lotes) and len(lotes[lote_actual_idx]) == 0:
        lote_actual_idx += 1

def tic_reloj():
    global reloj_global, lote_actual_idx, simulacion_activa

    if lote_actual_idx >= len(lotes):
        lbl_proceso_actual.config(text="*** SIMULACIÓN TERMINADA ***")
        simulacion_activa = False
        return

    if not pausado:
        reloj_global += 1
        
        p_actual = lotes[lote_actual_idx][0]
        p_actual["tt"] += 1
        p_actual["tr"] -= 1

        if p_actual["tr"] <= 0:
            p_terminado = lotes[lote_actual_idx].pop(0)
            p_terminado["nl"] = lote_actual_idx + 1
            procesos_terminados.append(p_terminado)
            avanzar_si_lote_vacio()

        actualizar_pantalla()

    ventana.after(1000, tic_reloj)

def actualizar_pantalla():
    if lote_actual_idx >= len(lotes):
        lbl_pendientes.config(text="# Lotes Pendientes: 0")
        lbl_reloj.config(text=f"Contador: {reloj_global}")
        return

    # Lotes Pendientes
    pendientes = max(0, len(lotes) - (lote_actual_idx + 1))
    lbl_pendientes.config(text=f"# Lotes Pendientes: {pendientes}")

    # Reloj Global
    lbl_reloj.config(text=f"Contador: {reloj_global}")

    # Columna izquierda (Lote Trabajado / Espera)
    txt_lote = "Lote Trabajado\n"
    txt_lote += f"{'ID':<5}{'TME':<5}{'TT':<5}\n"
    for p in lotes[lote_actual_idx][1:]:
        txt_lote += f"{p['id']:<5}{p['tme']:<5}{p['tt']:<5}\n"
    lbl_lote_actual.config(text=txt_lote)

    # Columna central (Ejecución)
    if len(lotes[lote_actual_idx]) > 0:
        p_actual = lotes[lote_actual_idx][0]
        txt_proc = "Ejecución\n"
        txt_proc += f"ID:  {p_actual['id']}\n"
        txt_proc += f"Ope: {p_actual['operacion']}\n"
        txt_proc += f"TME: {p_actual['tme']}\n"
        txt_proc += f"TT:  {p_actual['tt']}\n"
        txt_proc += f"TR:  {p_actual['tr']}\n"
        lbl_proceso_actual.config(text=txt_proc)

    # Columna derecha (Terminados)
    txt_term = "Terminados\n"
    txt_term += f"{'ID':<4}{'Ope':<12}{'Res.':<10}{'NL.':<4}\n"
    for p_term in procesos_terminados:
        txt_term += f"{p_term['id']:<4}{p_term['operacion']:<12}{str(p_term['resultado']):<10}{p_term['nl']:<4}\n"
    lbl_terminados.config(text=txt_term)

ventana.mainloop()