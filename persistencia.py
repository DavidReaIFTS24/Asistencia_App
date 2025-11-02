import json  # Módulo estándar de Python para trabajar con JSON (JavaScript Object Notation).
import os    # Módulo para interactuar con el sistema operativo (rutas, archivos).
from datetime import datetime  # Para generar marcas de tiempo en los backups.

# CONSTANTES DE ARCHIVO
RUTA_DATOS = "datos_asistencia.json"  # Nombre del archivo donde se guardarán los datos.
RUTA_BACKUP_DIR = "backups"           # Carpeta donde se guardarán las copias de seguridad.

def guardar_datos(datos: dict) -> bool:
    """
    Guarda los datos proporcionados en el archivo JSON, creando antes una copia de seguridad.

    :param datos: Diccionario con la estructura {'alumnos': [...], 'asistencias': [...]}.
    :return: True si la operación fue exitosa, False en caso contrario.
    """
    try:
        # 1. MECANISMO DE BACKUP AUTOMATIZADO
        # Solo hacemos backup si el archivo principal existe y no está vacío.
        if os.path.exists(RUTA_DATOS) and os.path.getsize(RUTA_DATOS) > 0:
            crear_backup(RUTA_DATOS) # Llama a la función para crear la copia de seguridad.

        # 2. ESCRITURA DEL ARCHIVO PRINCIPAL
        # Abre el archivo en modo escritura ('w') con codificación UTF-8.
        # 'indent=4' hace que el JSON sea legible con saltos de línea y tabulaciones.
        with open(RUTA_DATOS, 'w', encoding='utf-8') as archivo:
            json.dump(datos, archivo, indent=4) # Escribe el diccionario 'datos' en el archivo.

        return True # Retorna True si todo salió bien.

    except IOError as e:
        # Captura errores de I/O (ej. falta de permisos, disco lleno).
        print(f"Error de escritura/permisos en {RUTA_DATOS}: {e}")
        return False
    except Exception as e:
        # Captura cualquier otro error durante el proceso de guardado.
        print(f"Error inesperado al guardar datos: {e}")
        return False

def cargar_datos() -> dict:
    """
    Carga los datos desde el archivo JSON o devuelve una estructura vacía si no existe.

    :return: Diccionario con la estructura de datos cargada.
    """
    if not os.path.exists(RUTA_DATOS):
        # Si el archivo no existe, devuelve una estructura de datos inicial vacía.
        return {"alumnos": [], "asistencias": []}

    try:
        # Abre el archivo en modo lectura ('r') con codificación UTF-8.
        with open(RUTA_DATOS, 'r', encoding='utf-8') as archivo:
            datos = json.load(archivo) # Lee y convierte el contenido JSON a un diccionario.

        # Validación básica: Asegura que las claves principales existan.
        if 'alumnos' not in datos or 'asistencias' not in datos:
            raise ValueError("Estructura JSON inválida o corrupta.")

        return datos # Retorna los datos cargados.

    except json.JSONDecodeError as e:
        # Control de error: El JSON está corrupto (no es válido).
        print(f"Error: El archivo JSON está corrupto o mal formado. Detalles: {e}")
        # En caso de corrupción, devuelve la estructura vacía para evitar fallos.
        return {"alumnos": [], "asistencias": []}
    except IOError as e:
        # Control de error: Problemas de lectura (ej. permisos).
        print(f"Error de lectura/permisos en {RUTA_DATOS}: {e}")
        return {"alumnos": [], "asistencias": []}
    except ValueError as e:
        # Control de error: La estructura del JSON no es la esperada.
        print(f"Error de estructura en JSON: {e}")
        return {"alumnos": [], "asistencias": []}


def crear_backup(ruta_original: str):
    """
    Crea una copia de seguridad del archivo especificado en la carpeta 'backups'.

    :param ruta_original: Ruta del archivo a copiar (siempre RUTA_DATOS en este caso).
    """
    try:
        # Asegura que la carpeta de backups exista.
        os.makedirs(RUTA_BACKUP_DIR, exist_ok=True) # Crea la carpeta si no existe.

        # Genera un nombre de archivo de backup con marca de tiempo.
        # Ejemplo: datos_asistencia_20251102_190000.bak
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S") # Formato AAAAmmdd_HHMMSS.
        nombre_base = os.path.basename(ruta_original).split('.')[0] # Obtiene 'datos_asistencia'.
        ruta_backup = os.path.join(RUTA_BACKUP_DIR, f"{nombre_base}_{timestamp}.bak")

        # Abre el archivo original para lectura binaria ('rb') y el de backup para escritura binaria ('wb').
        with open(ruta_original, 'rb') as f_original, open(ruta_backup, 'wb') as f_backup:
            f_backup.write(f_original.read()) # Copia el contenido byte a byte.

        print(f"Copia de seguridad creada con éxito en: {ruta_backup}")

    except Exception as e:
        # Manejo de errores al crear el backup.
        print(f"Fallo al crear la copia de seguridad: {e}")