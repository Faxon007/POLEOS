import os

# Crear una instancia del FTPManager
BASE_DIR = r'C:\Poleos'
CONF_DIR = os.path.join(BASE_DIR, 'Conf')
ENC_FILE = os.path.join(CONF_DIR, 'adicional.enc')
DOWNLOAD_DIR = os.path.join(BASE_DIR, 'Descargas')
KEY_FILE = os.path.join(CONF_DIR, 'config.key')