import logging
from ftplib import FTP
import paramiko
from datetime import datetime, timedelta
import telnetlib
import time

class FTPServer:
    def __init__(self, pais, host, username, password, directory, title, protocol='ftp', port=21, timeout=10):
        self.pais = pais
        self.host = host
        self.username = username
        self.password = password
        self.directory = directory
        self.title = title
        self.protocol = protocol
        self.port = port
        self.connection = None
        self.timeout = timeout
        self.lines = []  # Variable para almacenar las líneas del archivo  
        
    def connect(self):
        try:
            if self.protocol == 'ftp':
                self.connection = FTP()
                print('Conectado')
                logging.info(f"Conectado a {self.username} {self.password} via ftp")                
                self.connection.connect(self.host, self.port)
                self.connection.login(user=self.username, passwd=self.password)
                logging.info(f"Conectado a {self.host} via ftp")                
            elif self.protocol == 'sftp':
                transport = paramiko.Transport((self.host, self.port))
                transport.connect(username=self.username, password=self.password)
                self.connection = paramiko.SFTPClient.from_transport(transport)
                logging.info(f"Conectado a {self.host} via sftp")                
            elif self.protocol == 'telnet':
                if 'zacamil' in self.title.lower():
                    ayer = datetime.now() - timedelta(days=1)        
                    f2 = ayer.strftime('%m/%d/%y')
                    
                    hoy = datetime.now()
                    f3 = hoy.strftime('%m/%d/%y')
                    print(f2)
                    print(f3)
                    self.connection = telnetlib.Telnet(self.host, self.port, self.timeout)                                    
                  
                    #ESPERA RECIBIR LOGIN
                    self.connection.read_until(b"login name:").decode('ascii')                    
                    
                    # Enviar nombre de usuario
                    self.connection.write(self.username.encode('ascii') + b"\r\n")
                    
                    #ESPERA RECIBIR password
                    self.connection.read_until(b"password:").decode('ascii')                                        
                    
                    # Enviar contraseña
                    self.connection.write(self.password.encode('ascii') + b"\r\n")                    
                    
                    #ESPERA RECIBIR DOMAIN
                    self.connection.read_until(b"Windows NT Domain:").decode('ascii')                    
                                        
                    self.connection.write(b"\r\n")
                    
                    #SALTO A SEGUNDO HOST
                    
                    #salto = "telnet SVZMLTSAP2a"
                    salto = "telnet svzmltsap2b"
                    self.connection.write(salto.encode('ascii') + b"\r\n") 
                    time.sleep(5)
                    
                    #ESPERA SEGUNDO LOGIN
                    #ESPERA RECIBIR LOGIN
                    output = self.connection.read_until(b"login name:").decode('ascii')                    
                    
                    segundoUsuario = "Administrator"
                    # Enviar nombre de usuario
                    self.connection.write(segundoUsuario.encode('ascii') + b"\r\n")
                    
                    #ESPERA RECIBIR password
                    output = self.connection.read_until(b"password:").decode('ascii')
                    
                    self.connection.write(b"\r\n")
                    
                    #ESPERA RECIBIR DOMAIN
                    output = self.connection.read_until(b"Windows NT Domain:").decode('ascii')                    
                                        
                    self.connection.write(b"\r\n")
                                        
                    comando = "y:"
                    self.connection.write(comando.encode('ascii') + b"\r\n")
                    comando = "cd " + self.directory
                    self.connection.write(comando.encode('ascii') + b"\r\n")
                    comando = "dir"
                    self.connection.write(comando.encode('ascii') + b"\r\n")
                    time.sleep(3)
                                                                                                   
                    output = self.connection.read_very_eager().decode('ascii')                    
                    
                    for line in output.splitlines():
                        if "Keep." in line and (f2 in line or f3 in line):
                            carpeta = line.split()[-1]
                            #print(carpeta)
                            comando = 'dir ' + carpeta
                            self.connection.write(comando.encode('ascii') + b"\r")
                            #self.connection.read_until(b"bytes free")
                            time.sleep(3)
                            output2 = self.connection.read_very_eager().decode('ascii')
                            #print(output2)                            
                            for line2 in output2.splitlines():
                                if ("ZMLT" in line2 and f2 in line2) or ("ZMLT" in line2 and "12:" in line2):
                                    partes = line2.split('.')
                                    sin_extension = ('.').join(partes[:-1])                                    
                                    self.lines.append(sin_extension)    
                                                                                                                                         
                    logging.info(f"Conectado a {self.host} via telnet")
                    
                if 'alcatel' in self.title.lower():
                    ayer = datetime.now() - timedelta(days=1)
                    f1 = ayer.strftime('%m/%d/%Y')
                    print('ingreso aqui')
                    self.connection = telnetlib.Telnet(self.host, self.port, self.timeout)  
                    
                    logging.info(f"Conectado a {self.host} en el puerto {self.port}")       
                    output = self.connection.read_until(b"login: ").decode('utf-8')
                    
                    self.connection.write(self.username.encode('utf-8') + b"\r")
                    output = self.connection.read_until(b"password: ").decode('utf-8')
                    
                    self.connection.write(self.password.encode('utf-8') + b"\r")                    
                    output = self.connection.read_until(b"C:\Documents and Settings\Administrator>")
                    
                    comando = "D:"
                    output = self.connection.write(comando.encode('utf-8') + b"\r")
                    
                    comando = ("cd /Alcatel/DataServer/Archive")
                    self.connection.write(comando.encode('utf-8') + b"\r")  
                    time.sleep(3)
                    comando = ("dir")            
                    output = self.connection.write(comando.encode('utf-8') + b"\r")   
                    time.sleep(10)
                    output = self.connection.read_very_eager().decode('utf-8')
                    print(output)
                    central="CMP1";
                    #output_file.write(f"\n{central}\n")
                    self.lines.append(f"\n{central}\n")    
                    
                    for line in output.splitlines():
                        if f1 in line:
                            if central in line:
                                if line.count('.') == 2:
                                    self.lines.append(f"{line}")    
                                    #output_file.write(f"{line}\n")
                    
                    central="MER3";
                    self.lines.append(f"\n{central}\n")    
                    #output_file.write(f"\n{central}\n")
                    
                    for line in output.splitlines():
                        if f1 in line:
                            if central in line:
                                if line.count('.') == 2:              
                                    self.lines.append(f"{line}")    
                                    #output_file.write(f"{line}\n")

                    central="ROMA4"; 
                    self.lines.append(f"\n{central}\n") 
                    #output_file.write(f"\n{central}\n")
                    
                    for line in output.splitlines():
                        if f1 in line:
                            if central in line:
                                if line.count('.') == 2:      
                                    self.lines.append(f"{line}")
                                    #output_file.write(f"{line}\n")
                if 'ssalu' in self.title.lower():                    
                    self.connection = telnetlib.Telnet(self.host, self.port, self.timeout)                                    
                  
                    #ESPERA RECIBIR LOGIN
                    self.connection.read_until(b"login:").decode('ascii')                    
                    
                    # Enviar nombre de usuario
                    self.connection.write(self.username.encode('ascii') + b"\r\n")
                    
                    #ESPERA RECIBIR password
                    self.connection.read_until(b"Password:").decode('ascii')                                        
                    
                    # Enviar contraseña
                    self.connection.write(self.password.encode('ascii') + b"\r\n")                     
                else:
                    self.connection = telnetlib.Telnet(self.host, self.port, self.timeout)
                    logging.info(f"Conectado a {self.host} via telnet {self.port}")
        except Exception as e:
            logging.exception(f'Error de conexion al servidor {self.host}')
            
    def special_login(self, login_command):
        if self.connection:
            # Enviar el comando especial de login y mostrar la respuesta
            self.connection.write(login_command.encode('ascii') + b"\n")
            time.sleep(1)  # Espera para recibir la respuesta del servidor
            response = self.connection.read_very_eager().decode('ascii')
            print("Respuesta del servidor después del login:")                        
        else:
            print("No hay conexión establecida para iniciar sesión")
                        
    def send_command_alcatel(self, output_file):    
        try:
            ayer = datetime.now() - timedelta(days=1)
            f1 = ayer.strftime('%m/%d/%Y')
            print("paso 2")            
            if self.connection:
                print("paso 3")
                for line in self.lines:                
                    output_file.write(f"{line} \n")
            else:
                print("La conexión no esta abierta.")
        except Exception as e:
            print(f"Error al ejecutar el comando: {e}")
    
    def send_command(self, command, output_file):
        ayer = datetime.now() - timedelta(days=1)
        f1 = ayer.strftime('%y.%m.%d.')
        f2 = ayer.strftime('%d%m%y')
        f3 = ayer.strftime('%y%m%d')
        
        print(command)
        
        if self.connection:
            self.connection.write(command.encode('ascii') + b"\n")
            time.sleep(2)  # Espera breve para recibir respuesta
            output = self.connection.read_very_eager().decode('ascii')
            # Dividir la salida en líneas y procesar línea por línea
            print(output)
            for line in output.splitlines():
                # Filtrar las líneas que contengan "AMA."
                if "AMA." in line:
                    if "DISPFILE:FILE=" not in line:
                        if f1 in line or f2 in line:
                            archivo = line[0:15]
                            peso = line[20:35]
                            pesor = int(peso.strip())*2048
                            output_file.write(f"{archivo}                         {pesor}\n")
                if "EST." in line or "VFO." in line:
                    if "DISPFILE:FILE=" not in line:
                        if f1 in line or f2 in line:
                            archivo = line[0:15]
                            peso = line[20:35]
                            pesor = int(peso.strip())*2048
                            output_file.write(f"{archivo}                         {pesor}\n")
                if f3 in line:                    
                    output_file.write(f"{line}\n")
                        
        else:
            print("No hay conexión establecida para enviar el comando")
                        
    def send_command_zac(self, output_file):
        try:
            for line in self.lines:                
                output_file.write(f"{line} \n")                        
        except Exception as e:
            logging.exception(f'Error de conexion al servidor {self.host}')
        
    def list_files(self, output_file):
        # Obtener la fecha de ayer
        ayer = datetime.now() - timedelta(days=1)

        # Formatear la fecha en el formato 'YY.MM.DD.'
        faristos = ayer.strftime('%y.%m.%d.')
        try:            
            if self.connection:
                if self.protocol == 'ftp':
                    self.connection.cwd(self.directory)
                    files = []
                    self.connection.retrlines('LIST', files.append)
                elif self.protocol == 'sftp':
                    files = self.connection.listdir_attr(self.directory)
                yesterday = datetime.now() - timedelta(days=1)
                if "secundario" not in self.title.lower(): 
                    output_file.write(f"\n{self.title}\n")
                if self.protocol == 'telnet':                    
                    if "aristos" in self.title.lower():
                        login_command = "NM51;poleos01;rppw-no;Siemens#1;"
                        self.special_login(login_command)
                        self.send_command('GW-SET-UGNE:FOS,ARIPE;',output_file)
                        self.send_command('GW-TASK:DISPFILE:FILE=AMA.' + faristos +';',output_file)               
                        self.send_command('GW-CLOSE;',output_file)                      
                    if "villa de guadalupe" in self.title.lower():                    
                        login_command = "NM51;poleos01;rppw-no;Siemens#1;"
                        self.special_login(login_command)
                        self.send_command('GW-SET-UGNE:FOS,GDLUP;',output_file)
                        self.send_command('GW-TASK:DISPFILE:FILE=AMA.;',output_file)
                        self.send_command('GW-CLOSE;',output_file)   
                    if "siemens esteli" in self.title.lower():
                        login_command = "NETM62;poleos01;RPPW-no;SiemensNi#64;";
                        self.special_login(login_command)
                        self.send_command('GW-SET-UGNE:FOS,EST;',output_file)
                        self.send_command('GW-TASK:DISPFILE:FILE=EST.;',output_file)
                        self.send_command('GW-CLOSE;',output_file)  
                    if "villa fontana" in self.title.lower():
                        login_command = "NETM62;poleos01;RPPW-no;SiemensNi#64;";
                        self.special_login(login_command)
                        self.send_command('GW-SET-UGNE:FOS,VF02;',output_file)
                        self.send_command('GW-TASK:DISPFILE:FILE=VFO.;',output_file)
                        self.send_command('GW-CLOSE;',output_file)
                    if "zacamil" in self.title.lower():
                        self.send_command_zac(output_file)
                    if "alcatel" in self.title.lower():
                        self.send_command_alcatel(output_file)   
                    if "ssalu fs1" in self.title.lower():                        
                        self.send_command('cd //opt//PlexDC//ENLFS1//Bill_data//ascii//secondary', output_file)
                        self.send_command('ls -l ', output_file)
                    if "ssalu fs2" in self.title.lower():
                        self.send_command('cd //opt//PlexDC//ENLFS2//Bill_data//ascii//secondary', output_file)
                        self.send_command('ls -l ', output_file)
                                         
                if self.protocol != 'telnet':
                    for file_info in files:
                        modify_time = None
                        if self.protocol == 'ftp':
                            parts = file_info.split(maxsplit=8)
                            if len(parts) >= 9:
                                permissions = parts[0]
                                owner = parts[2]
                                group = parts[3]
                                size = parts[4]
                                modify_time_str = ' '.join(parts[5:8])
                                try:
                                    modify_time = datetime.strptime(modify_time_str, '%b %d %H:%M')
                                    modify_time = modify_time.replace(year=yesterday.year)  # Assuming the current year
                                except ValueError:
                                    modify_time = datetime.strptime(modify_time_str, '%b %d %Y')
                                name = parts[8]
                            else:
                                #maneja el caso donde la linea no tiene el formato esperado
                                print(f"Formato inesperado para el archivo: {file_info}")
                        elif self.protocol == 'sftp':
                            permissions = file_info.st_mode
                            owner = file_info.st_uid
                            group = file_info.st_gid
                            size = file_info.st_size
                            modify_time = datetime.fromtimestamp(file_info.st_mtime)
                            name = file_info.filename
                            modify_time_str = modify_time.strftime('%b %d %H:%M')
                        if modify_time.date() == yesterday.date():
                            output_file.write(f"{permissions}    1 {owner}      {group}         {size:>10} {modify_time_str} {name}\n")
            else:
                print(f"Not connected to {self.host}")
        except Exception as e:
            logging.exception(f'Error de conexion al servidor {self.host}')

    def disconnect(self):
        if self.connection:
            if self.protocol == 'ftp':
                self.connection.quit()
            elif self.protocol == 'sftp':
                self.connection.close()
            elif self.protocol == 'telnet':
                self.connection.close()
            print(f"Desconectado de {self.host}")