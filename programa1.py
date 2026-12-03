import tkinter as tk
from tkinter import messagebox
lista_procesos = []
procesos_terminados = [] 
lotes = []

total_procesos = 0
procesos_capturados = 0

reloj_global = 0
lote_actual_idx = 0
proceso_actual_idx = 0
tiempo_transcurrido = 0
tiempo_restante = 0


ventana = tk.Tk()
ventana.geometry("800x600")
ventana.title("Simulador de Procesos por Lotes")


frame_inicio = tk.Frame(ventana)
frame_entrada = tk.Frame(ventana)
frame_simulador = tk.Frame(ventana)


def iniciar_captura():
    global total_procesos
    try:
        total_procesos = int(numProcesos.get())
        if total_procesos <= 0:
            raise ValueError
            
        frame_inicio.pack_forget()
        frame_entrada.pack(pady=10)
        titulo_entrada.config(text=f"Proceso 1 de {total_procesos}")
    except ValueError:
        messagebox.showerror("Error", "Ingresa un número mayor a 0.")

# ---- frame 1 ---


tk.Label(frame_inicio, text="Ingresa el número total de procesos:", font=("Arial", 14)).pack(pady=10)
numProcesos = tk.Entry(frame_inicio)
numProcesos.pack(pady=5)
tk.Button(frame_inicio, text="Comenzar", command=iniciar_captura, bg="pink", font=("Arial", 12, "bold")).pack(pady=15)

frame_inicio.pack(pady=100) 

#---frame 2--- 


titulo_entrada = tk.Label(frame_entrada, text="", font=("Times New Roman", 16, "bold"))
titulo_entrada.pack(pady=5)

tk.Label(frame_entrada, text="Nombre del programador:").pack()
nombreProgra = tk.Entry(frame_entrada)
nombreProgra.pack()

tk.Label(frame_entrada, text="ID del proceso (mayor a 0):").pack()
nombreID = tk.Entry(frame_entrada)
nombreID.pack()

tk.Label(frame_entrada, text="Duración del proceso (mayor a 0):").pack()
tiempo = tk.Entry(frame_entrada)
tiempo.pack()

tk.Label(frame_entrada, text="Operación (1=Suma, 2=Resta, 3=Mult, 4=Div, 5=Residuo):").pack()
in_operacion = tk.Entry(frame_entrada)
in_operacion.pack()

tk.Label(frame_entrada, text="Número 1:").pack()
entry1 = tk.Entry(frame_entrada)
entry1.pack()

tk.Label(frame_entrada, text="Número 2:").pack()
entry2 = tk.Entry(frame_entrada)
entry2.pack()

# ---- frame 3 ----
def guardar_proceso():
    global procesos_capturados
    
    try:
        id_proc = int(nombreID.get())
        if id_proc <= 0:
            messagebox.showerror("Error", "El ID debe ser mayor a 0.")
            return
            
        
        for p in lista_procesos:
            if p["id"] == id_proc:
                messagebox.showerror("Error", "El ID ya existe. Ingresa uno diferente.")
                return

        tme = int(tiempo.get())
        if tme <= 0:
            messagebox.showerror("Error", "El tiempo estimado debe ser mayor a 0.")
            return

       
        n1 = float(entry1.get())
        n2 = float(entry2.get())
        op = int(in_operacion.get())

        if op not in [1, 2, 3, 4, 5]:
            messagebox.showerror("Error", "Operación no válida. Elige del 1 al 5.")
            return

        if (op == 4 or op == 5) and n2 == 0:
            messagebox.showerror("Error", "Matemáticamente no se puede dividir ni sacar residuo entre 0.")
            return

        
        nombre = nombreProgra.get().strip()
        if not nombre:
            messagebox.showerror("Error", "El nombre del programador no puede estar vacío.")
            return

        
        res = 0
        signo = ""
        if op == 1: res = n1 + n2; signo = "+"
        elif op == 2: res = n1 - n2; signo = "-"
        elif op == 3: res = n1 * n2; signo = "*"
        elif op == 4: res = n1 / n2; signo = "/"
        elif op == 5: res = n1 % n2; signo = "%"

       
        nuevo_proceso = {
            "programador": nombre,
            "id": id_proc,
            "tiempo": tme,
            "operacion": f"{n1} {signo} {n2}",
            "resultado": res
        } # diccionario para guardar los datos
        
        lista_procesos.append(nuevo_proceso)
        procesos_capturados += 1
        
        
        if procesos_capturados < total_procesos:
            nombreProgra.delete(0, tk.END)
            nombreID.delete(0, tk.END)
            tiempo.delete(0, tk.END)
            in_operacion.delete(0, tk.END)
            entry1.delete(0, tk.END)
            entry2.delete(0, tk.END)
            titulo_entrada.config(text=f"Proceso {procesos_capturados + 1} de {total_procesos}")
        else:
            frame_entrada.pack_forget()
            iniciar_simulacion()

    except ValueError:
        messagebox.showerror("Error", "Por favor ingresa números donde se requiere (ID, Tiempo, Números).")

tk.Button(frame_entrada, text="Guardar Proceso", command=guardar_proceso, bg="lightblue", font=("Arial", 11, "bold")).pack(pady=20)

# ---- frame 4 ---


# se configura el frame principal para que tenga 3 columnas del mismo tamaño
frame_simulador.columnconfigure(0, weight=1)
frame_simulador.columnconfigure(1, weight=1)
frame_simulador.columnconfigure(2, weight=1)

# --- Lotes Pendientes ---
lbl_pendientes = tk.Label(frame_simulador, text="# Lotes Pendientes: 0", font=("Consolas", 14, "bold"))
lbl_pendientes.grid(row=0, column=0, columnspan=3, pady=10, sticky="w", padx=20)


frame_col1 = tk.Frame(frame_simulador)
frame_col1.grid(row=1, column=0, sticky="nw", padx=20)
lbl_lote_actual = tk.Label(frame_col1, text="Lote Trabajado\nID   TME", font=("Consolas", 12), justify="left")
lbl_lote_actual.pack(anchor="w")

# Columna Central: Proceso en Ejecución
frame_col2 = tk.Frame(frame_simulador)
frame_col2.grid(row=1, column=1, sticky="nw", padx=20)
lbl_proceso_actual = tk.Label(frame_col2, text="Ejecución\n...", font=("Consolas", 12), fg="blue", justify="left")
lbl_proceso_actual.pack(anchor="w")

# Columna Derecha: Procesos Terminados
frame_col3 = tk.Frame(frame_simulador)
frame_col3.grid(row=1, column=2, sticky="nw", padx=20)
lbl_terminados = tk.Label(frame_col3, text="Terminados\nID   Ope       Res.   NL.", font=("Consolas", 12), justify="left")
lbl_terminados.pack(anchor="w")

# --- Contador Global ---
lbl_reloj = tk.Label(frame_simulador, text="Contador: 0", font=("Consolas", 14, "bold"), fg="red")
lbl_reloj.grid(row=2, column=0, columnspan=3, pady=20, sticky="w", padx=20)

def iniciar_simulacion():
    global lotes, tiempo_restante
    
    lotes = [lista_procesos[i:i + 5] for i in range(0, len(lista_procesos), 5)]
    frame_simulador.pack(fill="both", expand=True)
    
    if lotes:
        tiempo_restante = lotes[0][0]["tiempo"]
        
    actualizar_pantalla()
    tic_reloj()

def tic_reloj():
    global reloj_global, tiempo_transcurrido, tiempo_restante
    global lote_actual_idx, proceso_actual_idx

    if lote_actual_idx >= len(lotes):
        lbl_proceso_actual.config(text="*** SIMULACIÓN TERMINADA ***")
        return 

    reloj_global += 1
    tiempo_transcurrido += 1
    tiempo_restante -= 1

    actualizar_pantalla()

    if tiempo_restante <= 0:
        
        proceso_terminado = lotes[lote_actual_idx][proceso_actual_idx]
        proceso_terminado["nl"] = lote_actual_idx + 1 
        procesos_terminados.append(proceso_terminado)
        
        tiempo_transcurrido = 0
        proceso_actual_idx += 1
        
        if proceso_actual_idx >= len(lotes[lote_actual_idx]):
            lote_actual_idx += 1
            proceso_actual_idx = 0
            
        if lote_actual_idx < len(lotes):
            tiempo_restante = lotes[lote_actual_idx][proceso_actual_idx]["tiempo"]

    ventana.after(1000, tic_reloj)

def actualizar_pantalla():
    if lote_actual_idx >= len(lotes):
        return

    #lotes Pendientes
    pendientes = len(lotes) - (lote_actual_idx + 1)
    lbl_pendientes.config(text=f"# Lotes Pendientes: {pendientes}")

    #reloj
    lbl_reloj.config(text=f"Contador: {reloj_global}")

    # columna izquierda
    txt_lote = "Lote Trabajado\n"
    txt_lote += f"{'ID':<5}{'TME':<5}\n"
    
    for i in range(proceso_actual_idx, len(lotes[lote_actual_idx])):
        p = lotes[lote_actual_idx][i]
        txt_lote += f"{p['id']:<5}{p['tiempo']:<5}\n"
    lbl_lote_actual.config(text=txt_lote)

    #columna del centro
    p_actual = lotes[lote_actual_idx][proceso_actual_idx]
    txt_proc = "Ejecución\n"
    txt_proc += f"ID:  {p_actual['id']}\n"
    txt_proc += f"Ope: {p_actual['operacion']}\n"
    txt_proc += f"TME: {p_actual['tiempo']}\n"
    txt_proc += f"TT:  {tiempo_transcurrido}\n"
    txt_proc += f"TR:  {tiempo_restante}\n"
    lbl_proceso_actual.config(text=txt_proc)

    # columna derecha
    txt_term = "Terminados\n"
    txt_term += f"{'ID':<4}{'Ope':<12}{'Res.':<10}{'NL.':<4}\n"
    for p_term in procesos_terminados:
        txt_term += f"{p_term['id']:<4}{p_term['operacion']:<12}{p_term['resultado']:<10}{p_term['nl']:<4}\n"
    lbl_terminados.config(text=txt_term)

ventana.mainloop()