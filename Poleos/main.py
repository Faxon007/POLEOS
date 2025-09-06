import os
import tkinter as tk
from tkinter import Menu, messagebox, filedialog
from tkinter import ttk
from datetime import datetime, timedelta
import logging
from ftplib import FTP
from ftp_manager import FTPManager
from conf import BASE_DIR, CONF_DIR, ENC_FILE, DOWNLOAD_DIR, KEY_FILE
from cryptography.fernet import Fernet


# Configuración del logger
fecha_actual = datetime.now().strftime("%d%m%Y")
nombrelog = f"{fecha_actual}.txt"

logging.basicConfig(filename='C:\\Poleos\\Poleos\\Logs\\Log_' + nombrelog, level=logging.INFO,
                    format='%(asctime)s - %(levelname)s - %(message)s')
         
def limpiar_formulario():
    #Limpia todos los widgets de la pantalla sin salir del programa.
    for widget in root.winfo_children():
        if isinstance(widget, tk.Frame):
            widget.destroy()

def editar_gestor():
    # Limpiar la ventana principal
    for widget in root.winfo_children():
        if isinstance(widget, tk.Frame):
            widget.destroy()

    # Crear el frame principal
    frame = tk.Frame(root, padx=20, pady=20, relief=tk.RAISED, borderwidth=2)
    frame.pack(pady=20, padx=20)

    # Título
    titulo = tk.Label(frame, text='Editar Servidor', font=('Arial', 20, 'bold'))
    titulo.grid(row=0, column=0, columnspan=2, pady=10)

    # País Combobox para buscar el servidor
    tk.Label(frame, text='País:', font=('Arial', 14)).grid(row=1, column=0, sticky='w', pady=5)
    pais_combobox = ttk.Combobox(frame, font=('Arial', 13), values=["GT", "SV", "HN", "NI", "CR", "IMS_SIXBEL"], state="readonly")
    pais_combobox.grid(row=1, column=1, sticky='ew', padx=5, pady=5)
    pais_combobox.set("GT")

    # Host Entry para buscar el servidor
    tk.Label(frame, text='Host:', font=('Arial', 14)).grid(row=2, column=0, sticky='w', pady=5)
    host_entry = tk.Entry(frame, font=('Arial', 13))
    host_entry.grid(row=2, column=1, sticky='ew', padx=5, pady=5)

    # Botón para cargar los datos del servidor
    def cargar_servidor():
        pais = pais_combobox.get().lower()
        host = host_entry.get() 
        
        username_entry.delete(0, tk.END)
        password_entry.delete(0, tk.END)
        directory_entry.delete(0, tk.END)
        title_entry.delete(0, tk.END)        
        protocolo_combobox.set('')  # Dejar en blanco el combobox de protocolo
        puerto_combobox.set('') 
                
        # Buscar el servidor en el manager
        server = next((s for s in manager.servers if s.pais == pais and s.host == host), None)
        if server:
            # Cargar los datos en el formulario de edición
            username_entry.insert(0, server.username)
            password_entry.insert(0, server.password)
            directory_entry.insert(0, server.directory)
            title_entry.insert(0, server.title)
            protocolo_combobox.set(server.protocol)
            puerto_combobox.set(str(server.port))
            
            # Guardar el host original en una variable (fuera del scope local)
            global original_host
            original_host = server.host
        else:
            messagebox.showerror("Error", f"No se encontró un servidor con host {host} en {pais}.")

    # Crear los campos de edición
    labels = ['Usuario:', 'Password:', 'Directorio:', 'Título:']
    for i, label in enumerate(labels):
        tk.Label(frame, text=label, font=('Arial', 14)).grid(row=i+3, column=0, sticky='w', pady=5)
    
    username_entry = tk.Entry(frame, font=('Arial', 13))
    username_entry.grid(row=3, column=1, sticky='ew', padx=5, pady=5)

    password_entry = tk.Entry(frame, font=('Arial', 13), show='*')
    password_entry.grid(row=4, column=1, sticky='ew', padx=5, pady=5)

    directory_entry = tk.Entry(frame, font=('Arial', 13))
    directory_entry.grid(row=5, column=1, sticky='ew', padx=5, pady=5)

    title_entry = tk.Entry(frame, font=('Arial', 13))
    title_entry.grid(row=6, column=1, sticky='ew', padx=5, pady=5)

    # Protocolo y Puerto Combobox
    tk.Label(frame, text='Protocolo:', font=('Arial', 14)).grid(row=7, column=0, sticky='w', pady=5)
    protocolo_combobox = ttk.Combobox(frame, font=('Arial', 13), values=["ftp", "sftp", "telnet"], state="readonly")
    protocolo_combobox.grid(row=7, column=1, sticky='ew', padx=5, pady=5)

    tk.Label(frame, text='Puerto:', font=('Arial', 14)).grid(row=8, column=0, sticky='w', pady=5)
    puerto_combobox = ttk.Combobox(frame, font=('Arial', 13), values=["21", "22", "23", "6666", "4568"], state="readonly")
    puerto_combobox.grid(row=8, column=1, sticky='ew', padx=5, pady=5)

    # Botón para guardar los cambios
    def guardar_cambios():
        pais = pais_combobox.get().lower()
        nuevo_host = host_entry.get()
        username = username_entry.get()
        password = password_entry.get()
        directory = directory_entry.get()
        title = title_entry.get()
        protocol = protocolo_combobox.get()
        port = int(puerto_combobox.get())

        # Actualizar el servidor, pasando el host original y el nuevo host
        if manager.update_server(pais, original_host, nuevo_host, username, password, directory, title, protocol, port):
            # Guardar los cambios en el archivo encriptado
            manager.save_servers()# <--- LLAMADA AQUÍ
            messagebox.showinfo("Éxito", f"Servidor actualizado correctamente.")
            limpiar_formulario()
        else:
            messagebox.showerror("Error", f"No se pudo actualizar el servidor.")

    # Botón para cargar los datos del servidor
    tk.Button(frame, text='Buscar', font=('Arial', 12), command=cargar_servidor).grid(row=2, column=2, pady=10)

    # Botones para guardar cambios y cancelar
    tk.Button(frame, text='Guardar Cambios', font=('Arial', 12), command=guardar_cambios).grid(row=10, column=1, padx=0, pady=10)
    tk.Button(frame, text='Cancelar', font=('Arial', 12), command=limpiar_formulario).grid(row=10, column=2, padx=0, pady=10)

def guardar_informacion(entradas):
    try:
      # Validar que todos los campos estén llenos
        for key, widget in entradas.items():
            if isinstance(widget, tk.Entry) and not widget.get().strip():
                messagebox.showwarning("Campos vacíos", f"Por favor completa el campo: {key}")
                return
            elif isinstance(widget, ttk.Combobox) and not widget.get().strip():
                messagebox.showwarning("Campos vacíos", f"Por favor selecciona una opción en: {key}")
                return
        
        # Si todo está lleno, proceder con la siguiente operación
        messagebox.showinfo("Éxito", "Todos los campos están completos. Procediendo con el guardado.")
         # Extraer los valores del formulario
        pais = entradas['Pais'].get().lower()
        host = entradas['Host:'].get()
        username = entradas['Usuario:'].get()
        password = entradas['Password:'].get()
        directory = entradas['Directorio:'].get()
        title = entradas['Título:'].get()
        protocol = entradas['Protocolo'].get()
        port = int(entradas['Puerto'].get())

        # Llamar a la función add_server de FTPManager
        manager.add_server(pais, host, username, password, directory, title, protocol, port)

        # Mostrar mensaje de éxito
        messagebox.showinfo("Éxito", "Servidor agregado exitosamente.")
        limpiar_formulario()
                
    except AttributeError as e:
        messagebox.showerror("Error", f"Ocurrió un error al guardar la información: {e}")

def listar_informacion():
    # Limpiar el contenido previo del frame principal
    for widget in root.winfo_children():
        if isinstance(widget, tk.Frame):
            widget.destroy()

    # Crear el frame principal
    frame = tk.Frame(root, padx=10, pady=10, relief=tk.RAISED, borderwidth=2)
    frame.pack(pady=10, padx=10, fill=tk.BOTH, expand=True)

    # Título
    titulo = tk.Label(frame, text='Gestores Configurados', font=('Arial', 14, 'bold'))
    titulo.grid(row=0, column=0, pady=5, columnspan=3)

    # Crear un Treeview para mostrar los datos en formato de tabla
    columns = ("pais", "host", "username", "directory", "title", "protocol", "port")
    
    tree = ttk.Treeview(frame, columns=columns, show="headings")
    
    # Definir encabezados de las columnas
    tree.heading("pais", text="País")
    tree.heading("host", text="Host")
    tree.heading("username", text="Usuario")
    tree.heading("directory", text="Directorio")
    tree.heading("title", text="Título")
    tree.heading("protocol", text="Protocolo")
    tree.heading("port", text="Puerto")

    # Definir el ancho de las columnas y habilitar stretch
    tree.column("pais", width=40, stretch=True)
    tree.column("host", width=100, stretch=True)
    tree.column("username", width=100, stretch=True)
    tree.column("directory", width=200, stretch=True)
    tree.column("title", width=150, stretch=True)
    tree.column("protocol", width=80, stretch=True)
    tree.column("port", width=60, stretch=True)

    # Diccionario para agrupar los servidores por país
    servers_by_country = {}
    for server in manager.servers:
        if server.pais not in servers_by_country:
            servers_by_country[server.pais] = []
        servers_by_country[server.pais].append(server)

    # Insertar datos en la tabla
    for pais, servers in servers_by_country.items():
        for server in servers:
            tree.insert("", "end", values=(
                server.pais.upper(),
                server.host,
                server.username,
                server.directory,
                server.title,
                server.protocol,
                server.port
            ))

    # Añadir barra de desplazamiento vertical
    v_scrollbar = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
    tree.configure(yscroll=v_scrollbar.set)
    v_scrollbar.grid(row=1, column=2, sticky="ns")

    # Añadir barra de desplazamiento horizontal
    h_scrollbar = ttk.Scrollbar(frame, orient="horizontal", command=tree.xview)
    tree.configure(xscroll=h_scrollbar.set)
    h_scrollbar.grid(row=2, column=0, sticky="ew", columnspan=2)

    # Empaquetar el Treeview
    tree.grid(row=1, column=0, sticky="nsew", padx=5, pady=5, columnspan=2)

    # Expandir el Treeview en el frame
    frame.grid_rowconfigure(1, weight=1)
    frame.grid_columnconfigure(0, weight=1)

    # Botón para limpiar el formulario o volver al menú principal
    cerrar_button = tk.Button(frame, text='Volver', command=limpiar_formulario, font=('Arial', 12))
    cerrar_button.grid(row=3, column=0, pady=10, columnspan=2)   

def agregar_informacion():
    # Limpiar la ventana principal
    for widget in root.winfo_children():
        if isinstance(widget, tk.Frame):
            widget.destroy()
       
    # Crear el frame principal
    frame = tk.Frame(root, padx=20, pady=20, relief=tk.RAISED, borderwidth=2)
    frame.pack(pady=20, padx=20)

    # Título
    titulo = tk.Label(frame, text='Formulario de Registro', font=('Arial', 20, 'bold'))
    titulo.grid(row=0, column=0, columnspan=2, pady=10)
    
    # Diccionario para almacenar las entradas
    entradas = {}

    # Crear labels e inputs con grid y mejor estilo
    labels = ['Host:', 'Usuario:', 'Password:', 'Directorio:', 'Título:']
    
    # País con Combobox
    tk.Label(frame, text='País:', font=('Arial', 14)).grid(row=1, column=0, sticky='w', pady=5)
    puerto_pais = ttk.Combobox(frame, font=('Arial', 13), values=["GT", "SV", "HN", "NI", "CR", "IMS_SIXBEL"], state="readonly")
    puerto_pais.grid(row=1, column=1, sticky='ew', padx=5, pady=5)
    puerto_pais.set("GT")
    entradas['Pais'] = puerto_pais

    # Inputs de texto
    for i, label in enumerate(labels):
        tk.Label(frame, text=label, font=('Arial', 14)).grid(row=i+2, column=0, sticky='w', pady=5)
        entry = tk.Entry(frame, font=('Arial', 13))
        if label == 'Password:':
            entry.config(show='*')  # Enmascarar el campo Password
        entry.grid(row=i+2, column=1, sticky='ew', padx=5, pady=5)
        entradas[label] = entry
    
    # Protocolo con Combobox (Fila 7)
    tk.Label(frame, text='Protocolo:', font=('Arial', 14)).grid(row=7, column=0, sticky='w', pady=5)
    protocolo_combobox = ttk.Combobox(frame, font=('Arial', 13), values=["ftp", "sftp", "telnet"], state="readonly")
    protocolo_combobox.grid(row=7, column=1, sticky='ew', padx=5, pady=5)
    protocolo_combobox.set("ftp")
    entradas['Protocolo'] = protocolo_combobox
    
    # Puerto con Combobox (Fila 8)
    tk.Label(frame, text='Puerto:', font=('Arial', 14)).grid(row=8, column=0, sticky='w', pady=5)
    puerto_combobox = ttk.Combobox(frame, font=('Arial', 13), values=["21", "22", "23", "6666", "4568"], state="readonly")
    puerto_combobox.grid(row=8, column=1, sticky='ew', padx=5, pady=5)
    puerto_combobox.set("21")
    entradas['Puerto'] = puerto_combobox

    # Botones
    boton_frame = tk.Frame(frame)
    boton_frame.grid(row=9, column=0, columnspan=2, pady=10)
    
    tk.Button(boton_frame, text='Guardar', font=('Arial', 12), command=lambda: guardar_informacion(entradas)).grid(row=0, column=0, padx=5)
    tk.Button(boton_frame, text='Cancelar', font=('Arial', 12), command=limpiar_formulario).grid(row=0, column=1, padx=5)
    
def generar_reporte(manager):
    # Limpiar la ventana principal
    for widget in root.winfo_children():
        if isinstance(widget, tk.Frame):
            widget.destroy()

    # Crear el frame principal
    frame = tk.Frame(root, padx=20, pady=20, relief=tk.RAISED, borderwidth=2)
    frame.pack(pady=20, padx=20)

    # Título
    titulo = tk.Label(frame, text='Generar Reporte Poleos', font=('Arial', 20, 'bold'))
    titulo.grid(row=0, column=0, columnspan=2, pady=10)

    # País Combobox
    tk.Label(frame, text='País:', font=('Arial', 14)).grid(row=1, column=0, sticky='w', pady=5)
    pais_combobox = ttk.Combobox(frame, font=('Arial', 13), values=["GT", "SV", "HN", "NI", "CR", "IMS_SIXBEL"], state="readonly")
    pais_combobox.grid(row=1, column=1, sticky='ew', padx=5, pady=5)
    pais_combobox.set("GT")
            
def generar_reporte(manager):
    # Limpiar la ventana principal
    for widget in root.winfo_children():
        if isinstance(widget, tk.Frame):
            widget.destroy()

    # Crear el frame principal
    frame = tk.Frame(root, padx=20, pady=20, relief=tk.RAISED, borderwidth=2)
    frame.pack(pady=20, padx=20)

    # Título
    titulo = tk.Label(frame, text='Generar Reporte Poleos', font=('Arial', 20, 'bold'))
    titulo.grid(row=0, column=0, columnspan=2, pady=10)

    # País Combobox
    tk.Label(frame, text='País:', font=('Arial', 14)).grid(row=1, column=0, sticky='w', pady=5)
    pais_combobox = ttk.Combobox(frame, font=('Arial', 13), values=["GT", "SV", "HN", "NI", "CR", "IMS_SIXBEL"], state="readonly")
    pais_combobox.grid(row=1, column=1, sticky='ew', padx=5, pady=5)
    pais_combobox.set("GT")
                
    def generar():
        #Desactivar el botón "Generar Reporte"
        generar_btn.config(state=tk.DISABLED)
        
        # Solicitar al usuario que seleccione el país
        pais = pais_combobox.get().lower()
        if not pais:
            messagebox.showwarning("Advertencia", "Por favor seleccione un país.")
            generar_btn.config(state=tk.NORMAL)
            return
              
        # Crear el archivo de reporte en la carpeta seleccionada
        today_date = datetime.now().strftime('%Y-%m-%d')
        output_filename = os.path.join(DOWNLOAD_DIR, f"{pais}_poleos_{today_date}.txt")
        os.makedirs(DOWNLOAD_DIR, exist_ok=True)
        
        # Inicializar la barra de progreso
        progress_bar['value'] = 1
        root.update_idletasks()
        
        try:
            with open(output_filename, 'w') as output_file:
                manager.list_all_files(output_file, pais, progress_bar, root)  # Llamada a la función del manager
            progress_bar['value'] = 100
            root.update_idletasks()        
            messagebox.showinfo("Éxito", f"Reporte guardado en {output_filename}")            
        except Exception as e:
            messagebox.showerror("Error", f"Error al generar el reporte: {str(e)}")
        finally:
            # Reactivar el botón "Generar Reporte"            
            generar_btn.config(state=tk.NORMAL)
                
    # Botón para generar el reporte        
    generar_btn = tk.Button(frame, text='Generar Reporte', font=('Arial', 12), command=generar)
    generar_btn.grid(row=2, column=0, columnspan=2, padx=5, pady=10, sticky='ew')
    tk.Button(frame, text='Cancelar', font=('Arial', 12), command=limpiar_formulario).grid(row=3, column=0, columnspan=2, padx=5, pady=10, sticky='ew')
    
    # Barra de progreso
    progress_bar = ttk.Progressbar(frame, orient='horizontal', mode='determinate')
    progress_bar.grid(row=4, column=0, columnspan=2, padx=5, pady=10, sticky='ew')
        
    # Listbox
    tk.Label(frame, text='Lista de Reportes:', font=('Arial', 14)).grid(row=5, column=0, sticky='w', pady=5)
    listbox = tk.Listbox(frame, font=('Arial', 13), height=4, width=10)
    listbox.grid(row=6, column=0, sticky='ew', padx=5, pady=5)

    # Agregar algunos elementos al Listbox
    for item in ["Reporte 1", "Reporte 2", "Reporte 3"]:
        listbox.insert(tk.END, item)


    

def eliminar_servidor(manager):
    # Limpiar la ventana principal
    for widget in root.winfo_children():
        if isinstance(widget, tk.Frame):
            widget.destroy()

    # Crear el frame principal
    frame = tk.Frame(root, padx=20, pady=20, relief=tk.RAISED, borderwidth=2)
    frame.pack(pady=20, padx=20)

    # Título
    titulo = tk.Label(frame, text='Eliminar Servidor', font=('Arial', 20, 'bold'))
    titulo.grid(row=0, column=0, columnspan=2, pady=10)

    # País Combobox
    tk.Label(frame, text='País:', font=('Arial', 14)).grid(row=1, column=0, sticky='w', pady=5)
    pais_combobox = ttk.Combobox(frame, font=('Arial', 13), values=["GT", "SV", "HN", "NI", "CR", "IMS_SIXBEL"], state="readonly")
    pais_combobox.grid(row=1, column=1, sticky='ew', padx=5, pady=5)
    pais_combobox.set("GT")

    # Host Entry
    tk.Label(frame, text='Host:', font=('Arial', 14)).grid(row=2, column=0, sticky='w', pady=5)
    host_entry = tk.Entry(frame, font=('Arial', 13))
    host_entry.grid(row=2, column=1, sticky='ew', padx=5, pady=5)

    # Función para eliminar el servidor
    def eliminar():
        pais = pais_combobox.get().lower()
        host = host_entry.get()
        
        # Validar que ambos campos estén llenos
        if not pais or not host:
            messagebox.showwarning("Faltan Datos", "Por favor, ingrese tanto el País como el Host.")
            return
        
        # Llamar a la función remove_server del manager
        manager.remove_server(pais, host)
        messagebox.showinfo("Eliminado", f"Servidor en {pais} con host {host} eliminado.")
        
        # Limpiar el formulario después de la eliminación exitosa
        limpiar_formulario()
    
    # Botones
    tk.Button(frame, text='Eliminar', font=('Arial', 12), command=eliminar).grid(row=3, column=0, padx=5, pady=10)
    tk.Button(frame, text='Cancelar', font=('Arial', 12), command=limpiar_formulario).grid(row=3, column=1, padx=5, pady=10)

def acerca_de():
    # Limpiar la ventana principal
    for widget in root.winfo_children():
        if isinstance(widget, tk.Frame):
            widget.destroy()
            
    # Crear el frame principal
    frame = tk.Frame(root, padx=20, pady=20, relief=tk.RAISED, borderwidth=2)
    frame.pack(pady=20, padx=20)

    # Título
    titulo = tk.Label(frame, text='Acerca de', font=('Arial', 20, 'bold'))
    titulo.grid(row=0, column=0, columnspan=2, pady=10)
    
    titulo = tk.Label(frame, text='App Poleos', font=('Arial', 14))
    titulo.grid(row=2, column=0, columnspan=2, pady=10)
    
    titulo = tk.Label(frame, text='Elaborado por:', font=('Arial', 14))
    titulo.grid(row=3, column=0, columnspan=2, pady=10)
    
    titulo = tk.Label(frame, text='KPI & CALIDAD OPERATIVA - GERENCIA O&M', font=('Arial', 14))
    titulo.grid(row=4, column=0, columnspan=2, pady=10)
    
    # Botones
    tk.Button(frame, text='Aceptar', font=('Arial', 12), command=limpiar_formulario).grid(row=6, column=0, padx=5, pady=10)

def load_or_generate_key():
    if os.path.exists(KEY_FILE):
        with open(KEY_FILE, 'rb') as file:
            key = file.read()
    else:
        key = Fernet.generate_key()
        os.makedirs(CONF_DIR, exist_ok=True)
        with open(KEY_FILE, 'wb') as file:
            file.write(key)
    return key
    
root = tk.Tk()
root.title('Poleos')
root.geometry('500x500')

key = load_or_generate_key()
manager = FTPManager(key)

menubar = Menu(root)
root.config(menu=menubar)

file_menu = Menu(menubar, tearoff=0)
menubar.add_cascade(label='Archivo', menu=file_menu)
file_menu.add_command(label='Agregar', command=agregar_informacion)
file_menu.add_command(label='Listar', command=listar_informacion)
file_menu.add_command(label='Editar', command=editar_gestor)
file_menu.add_command(label='Eliminar', command=lambda: eliminar_servidor(manager))  # Cambiar aquí
file_menu.add_separator()
file_menu.add_command(label='Salir', command=root.quit)

report_menu = Menu(menubar, tearoff=0)
menubar.add_cascade(label='Reporte', menu=report_menu)
report_menu.add_command(label='Generar Reporte Poleos', command=lambda: generar_reporte(manager))

report_menu = Menu(menubar, tearoff=0)
menubar.add_cascade(label='Ayuda', menu=report_menu)
report_menu.add_command(label='Acerca de',command=acerca_de)

# Crear la barra de progreso
#progress_bar = ttk.Progressbar(root, orient='horizontal', mode='determinate')
#progress_bar.pack(pady=10)

root.mainloop()