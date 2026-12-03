import tkinter as tk
from tkinter import messagebox
import random


# VARIABLES GLOBALES Y ESTADO DEL SISTEMA

cola_nuevos = []
cola_listos = []
cola_bloqueados = []
proceso_ejecucion = None
procesos_terminados = [] 

total_procesos = 0
reloj_global = 0
pausado = False
simulacion_activa = False

ventana = tk.Tk()
ventana.geometry("1000x650") # Ligeramente más ancho para la tabla final
ventana.title("Simulador de Procesos: Algoritmo FCFS (5 Estados)")

frame_inicio = tk.Frame(ventana)
frame_simulador = tk.Frame(ventana)


# LÓGICA DE GESTIÓN DE ESTADOS Y MEMORIA

def generar_procesos_automaticos(total):
    procesos = []
    operadores = ['+', '-', '*', '/', '%']
    for i in range(1, total + 1):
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

        # Diccionario con todos los tiempos 
        procesos.append({
            "id": i,
            "tme": tme,
            "operacion": f"{n1} {op} {n2}",
            "resultado_esperado": res,
            "resultado_final": None,
            "tt": 0,          # Tiempo Transcurrido (Servicio real)
            "tr": tme,        # Tiempo Restante
            "tiempo_bloqueado": 0,
            
            # Tiempos de cálculo
            "llegada": None,
            "finalizacion": None,
            "retorno": None,
            "respuesta": None,
            "espera": None,
            "respondido": False 
        })
    return procesos

# NAVEGACIÓN / FUNCIÓN NUEVA: Crear un proceso dinámico en ejecución
def crear_nuevo_proceso():
    global total_procesos, cola_nuevos
    total_procesos += 1
    
    operadores = ['+', '-', '*', '/', '%']
    op = random.choice(operadores)
    n1 = random.randint(1, 99)
    n2 = random.randint(1 if op in ['/', '%'] else 0, 99)

    if op == '+': res = n1 + n2
    elif op == '-': res = n1 - n2
    elif op == '*': res = n1 * n2
    elif op == '/': res = round(n1 / n2, 2)
    elif op == '%': res = n1 % n2

    tme = random.randint(5, 20)

    nuevo_p = {
        "id": total_procesos,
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

    cola_nuevos.append(nuevo_p)
    admitir_nuevos()
    despachar_proceso()
    actualizar_pantalla()

def procesos_en_memoria():
    # Máximo 5 procesos entre Listos, Ejecución y Bloqueados
    en_ejecucion = 1 if proceso_ejecucion else 0
    return len(cola_listos) + en_ejecucion + len(cola_bloqueados)

def admitir_nuevos():
    # Ingresa procesos al sistema si hay espacio en memoria 
    while procesos_en_memoria() < 5 and cola_nuevos:
        p = cola_nuevos.pop(0)
        p["llegada"] = reloj_global
        cola_listos.append(p)

def despachar_proceso():
    global proceso_ejecucion
    # Si el procesador está libre y hay procesos listos, sube el primero
    if proceso_ejecucion is None and cola_listos:
        proceso_ejecucion = cola_listos.pop(0)
        # Calcular tiempo de respuesta si es la primera vez que se atiende
        if not proceso_ejecucion["respondido"]:
            proceso_ejecucion["respuesta"] = reloj_global - proceso_ejecucion["llegada"]
            proceso_ejecucion["respondido"] = True

def terminar_proceso(p, error=False):
    p["finalizacion"] = reloj_global
    p["retorno"] = p["finalizacion"] - p["llegada"]
    p["espera"] = p["retorno"] - p["tt"]  # TT actúa como Tiempo de Servicio
    
    if error:
        p["resultado_final"] = "ERROR"
    else:
        p["resultado_final"] = p["resultado_esperado"]
        
    procesos_terminados.append(p)


def iniciar_captura():
    global total_procesos, cola_nuevos, simulacion_activa, reloj_global
    try:
        total_procesos = int(numProcesos.get())
        if total_procesos <= 0:
            raise ValueError
            
        frame_inicio.pack_forget()
        
        # Iniciar sistema FCFS
        reloj_global = 0
        cola_nuevos = generar_procesos_automaticos(total_procesos)
        
        admitir_nuevos()
        despachar_proceso()
        
        frame_simulador.pack(fill="both", expand=True)
        ventana.focus_set()
        simulacion_activa = True
        
        actualizar_pantalla()
        tic_reloj()
        
    except ValueError:
        messagebox.showerror("Error", "Ingresa un número mayor a 0.")

tk.Label(frame_inicio, text="Ingresa el número total de procesos:", font=("Arial", 14)).pack(pady=10)
numProcesos = tk.Entry(frame_inicio)
numProcesos.pack(pady=5)
tk.Button(frame_inicio, text="Comenzar ", command=iniciar_captura, bg="pink", font=("Arial", 12, "bold")).pack(pady=15)
frame_inicio.pack(pady=150) 


frame_simulador.columnconfigure(0, weight=1)
frame_simulador.columnconfigure(1, weight=1)
frame_simulador.columnconfigure(2, weight=1)

lbl_pendientes = tk.Label(frame_simulador, text="Procesos Nuevos: 0", font=("Consolas", 14, "bold"))
lbl_pendientes.grid(row=0, column=0, columnspan=3, pady=10, sticky="w", padx=20)

# Columna 1: Listos y Bloqueados
frame_col1 = tk.Frame(frame_simulador)
frame_col1.grid(row=1, column=0, sticky="nw", padx=20)
lbl_cola_listos = tk.Label(frame_col1, text="Cola de Listos\nID   TME  TT", font=("Consolas", 12), justify="left")
lbl_cola_listos.pack(anchor="w", pady=(0, 15))

lbl_cola_bloqueados = tk.Label(frame_col1, text="Cola de Bloqueados\nID   TTB", font=("Consolas", 12), justify="left", fg="purple")
lbl_cola_bloqueados.pack(anchor="w")

# Columna 2: Ejecución
frame_col2 = tk.Frame(frame_simulador)
frame_col2.grid(row=1, column=1, sticky="nw", padx=20)
lbl_proceso_actual = tk.Label(frame_col2, text="Ejecución\n...", font=("Consolas", 12), fg="blue", justify="left")
lbl_proceso_actual.pack(anchor="w")

# Columna 3: Terminados
frame_col3 = tk.Frame(frame_simulador)
frame_col3.grid(row=1, column=2, sticky="nw", padx=20)
lbl_terminados = tk.Label(frame_col3, text="Terminados\nID   Ope          Res.", font=("Consolas", 12), justify="left")
lbl_terminados.pack(anchor="w")

lbl_reloj = tk.Label(frame_simulador, text="Contador: 0", font=("Consolas", 14, "bold"), fg="red")
lbl_reloj.grid(row=2, column=0, columnspan=3, pady=10, sticky="w", padx=20)

lbl_controles = tk.Label(frame_simulador, text="Controles: [E] Interrupción | [W] Error | [P] Pausa | [C] Continuar | [N] Nuevo Proceso", font=("Arial", 10, "bold"))
lbl_controles.grid(row=3, column=0, columnspan=3, pady=5, sticky="w", padx=20)


# EVENTOS DEL TECLADO

def responder_tecla(event):
    global pausado, proceso_ejecucion

    if not simulacion_activa: return
    tecla = event.char.upper()

    if tecla == 'P':
        pausado = True
    elif tecla == 'C' and pausado:
        pausado = False
    elif tecla == 'N':
        crear_nuevo_proceso()
    elif not pausado and proceso_ejecucion:
        if tecla == 'E':
            # Interrupción: Pasa a Bloqueados 
            proceso_ejecucion["tiempo_bloqueado"] = 0
            cola_bloqueados.append(proceso_ejecucion)
            proceso_ejecucion = None
            
            admitir_nuevos()
            despachar_proceso()
            actualizar_pantalla()

        elif tecla == 'W':
            # Error
            terminar_proceso(proceso_ejecucion, error=True)
            proceso_ejecucion = None
            
            admitir_nuevos()
            despachar_proceso()
            actualizar_pantalla()

ventana.bind("<Key>", responder_tecla)


def tic_reloj():
    global reloj_global, proceso_ejecucion, simulacion_activa

    if len(procesos_terminados) == total_procesos:
        simulacion_activa = False
        mostrar_tabla_final()
        return

    if not pausado:
        reloj_global += 1
        
        # Gestionar Cola de Bloqueados
      
        for p in list(cola_bloqueados):
            p["tiempo_bloqueado"] += 1
            if p["tiempo_bloqueado"] >= 8:
                p["tiempo_bloqueado"] = 0
                cola_bloqueados.remove(p)
                cola_listos.append(p) # Retorna a listos

        # Gestionar Proceso en Ejecución
        if proceso_ejecucion:
            proceso_ejecucion["tt"] += 1
            proceso_ejecucion["tr"] -= 1

            # Si el proceso concluyó su TME
            if proceso_ejecucion["tr"] <= 0:
                terminar_proceso(proceso_ejecucion, error=False)
                proceso_ejecucion = None

        # Administrar Memoria y CPU
        admitir_nuevos()
        despachar_proceso()
        actualizar_pantalla()

    ventana.after(1000, tic_reloj)

def actualizar_pantalla():
    if not simulacion_activa: return

    lbl_pendientes.config(text=f"Procesos Nuevos: {len(cola_nuevos)}")
    lbl_reloj.config(text=f"Contador: {reloj_global}")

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
        txt_proc += f"ID:  {proceso_ejecucion['id']}\n"
        txt_proc += f"Ope: {proceso_ejecucion['operacion']}\n"
        txt_proc += f"TME: {proceso_ejecucion['tme']}\n"
        txt_proc += f"TT:  {proceso_ejecucion['tt']}\n"
        txt_proc += f"TR:  {proceso_ejecucion['tr']}\n"
        lbl_proceso_actual.config(text=txt_proc)
    else:
        lbl_proceso_actual.config(text="Ejecución\n(Vacío)")

    # Procesos Terminados
    txt_term = "Terminados\n"
    txt_term += f"{'ID':<4}{'Ope':<12}{'Res.':<10}\n"
    for p in procesos_terminados:
        res_str = str(p['resultado_final'])
        txt_term += f"{p['id']:<4}{p['operacion']:<12}{res_str:<10}\n"
    lbl_terminados.config(text=txt_term)

def mostrar_tabla_final():
    
    frame_simulador.pack_forget()
    
    frame_tabla = tk.Frame(ventana)
    frame_tabla.pack(fill="both", expand=True, padx=20, pady=20)
    
    tk.Label(frame_tabla, text="SIMULACIÓN CONCLUIDA - TABLA DE TIEMPOS", font=("Arial", 16, "bold")).pack(pady=10)
    
    txt_final = f"{'ID':<5}{'Operación':<12}{'Res':<10}{'TME':<6}{'Lleg':<6}{'Fin':<6}{'Ret':<6}{'Resp':<6}{'Esp':<6}{'Serv':<6}\n"
    txt_final += "-" * 75 + "\n"
    
    # Ordenar por ID
    procesos_ordenados = sorted(procesos_terminados, key=lambda x: x['id'])
    
    for p in procesos_ordenados:
        txt_final += f"{p['id']:<5}{p['operacion']:<12}{str(p['resultado_final']):<10}{p['tme']:<6}{p['llegada']:<6}{p['finalizacion']:<6}{p['retorno']:<6}{p['respuesta']:<6}{p['espera']:<6}{p['tt']:<6}\n"
    
    lbl_tabla = tk.Label(frame_tabla, text=txt_final, font=("Consolas", 12), justify="left")
    lbl_tabla.pack(anchor="w")

ventana.mainloop()