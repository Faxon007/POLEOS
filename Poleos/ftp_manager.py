import json
import os
from ftp_server import FTPServer  # Importa la clase FTPServer
import logging
from cryptography.fernet import Fernet
from conf import BASE_DIR, CONF_DIR, ENC_FILE, DOWNLOAD_DIR, KEY_FILE
import tkinter as tk
from tkinter import ttk, messagebox

class FTPManager:
    def __init__(self, key):
        self.servers = []
        self.key = key
        self.cipher = Fernet(key)
        self.filepath = ENC_FILE
        self.load_servers()

    def add_server(self, pais, host, username, password, directory, title, protocol='ftp', port=21):
        server = FTPServer(pais, host, username, password, directory, title, protocol, port)
        self.servers.append(server)
        self.save_servers()
        print(f"Servidor {title} agregado.")

    def remove_server(self, pais, host):        
        self.servers = [server for server in self.servers if not (server.pais == pais and server.host == host)]
        self.save_servers()
        print(f"Servidor {host} eliminado.")

    def list_all_files(self, output_file, pais,  progress_bar, root):
        try:            
            total_servers = len([server for server in self.servers if server.pais == pais])
            processed_servers = 0
            for server in self.servers:                
                #print(server.pais)                
                if server.pais == pais:                    
                    server.connect()
                    server.list_files(output_file)
                    server.disconnect() 
                    
                    # Actualizar la barra de progreso
                    processed_servers += 1
                    progress_bar['value'] = (processed_servers / total_servers) * 100
                    root.update_idletasks()
                    
        except Exception as e:
            logging.exception(f'Error al listar los archivos')

    def show_servers(self):
        servers_by_country = {}
        for server in self.servers:
            if server.pais not in servers_by_country:
                servers_by_country[server.pais] = []
            servers_by_country[server.pais].append(server)
            
        for pais, servers in servers_by_country.items():
            print(f"\nPais: {pais}")
            print("-" * 30)
            for server in servers:
                print(f"Host: {server.host}, Username: {server.username}, Directory: {server.directory}, Title: {server.title}, Protocol: {server.protocol}, Port: {server.port}")

    def save_servers(self):
        data = [{'pais': s.pais, 'host': s.host, 'username': s.username, 'password': s.password, 'directory': s.directory, 'title': s.title, 'protocol': s.protocol, 'port': s.port} for s in self.servers]
        encrypted_data = self.cipher.encrypt(json.dumps(data).encode())
        with open(self.filepath, 'wb') as file:
            file.write(encrypted_data)

    def load_servers(self):
        if os.path.exists(self.filepath):
            with open(self.filepath, 'rb') as file:
                encrypted_data = file.read()
            data = json.loads(self.cipher.decrypt(encrypted_data).decode())
            for server_data in data:
                self.add_server(**server_data)
                
    def update_server(self, pais, original_host, nuevo_host, username, password, directory, title, protocol, port):
        # Buscar el servidor con el host original
        for server in self.servers:
            if server.pais == pais and server.host == original_host:
                # Actualizar los datos del servidor, incluyendo el nuevo host
                server.host = nuevo_host
                server.username = username
                server.password = password
                server.directory = directory
                server.title = title
                server.protocol = protocol
                server.port = port
                return True
        return False