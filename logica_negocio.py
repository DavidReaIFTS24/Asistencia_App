# logica_negocio.py

from persistencia import cargar_datos, guardar_datos # Importa las funciones de persistencia.
import datetime 
import random # Para simulación de asistencias.
from faker import Faker # Librería para generar nombres y datos de prueba.

# Inicializa la simulación de datos (Faker) en español para nombres.
FAKE = Faker('es_ES')

class ControlAsistencia:
    """
    Clase central que maneja la lógica de negocio (CRUD, Asistencias, Simulador).
    Sigue el principio de Responsabilidad Única (SRP).
    """
    def __init__(self):
        """Inicializa el control, cargando los datos al inicio."""
        self._datos = cargar_datos() # Carga los datos del JSON al iniciar la clase.
        print("Datos cargados exitosamente.")

    def _guardar_y_actualizar(self) -> bool:
        """Función interna para guardar los datos actualizados."""
        return guardar_datos(self._datos)

    # --- Lógica de Alumnos (CRUD) ---

    def crear_alumno(self, dni: str, nombre: str, apellido: str) -> str:
        """
        Crea un nuevo alumno.
        :return: Mensaje de estado (éxito o error).
        """
        dni = dni.strip().upper()
        nombre = nombre.strip().title() 
        apellido = apellido.strip().title()

        if not (dni and nombre and apellido):
            return "Error: Todos los campos (DNI, Nombre, Apellido) son obligatorios."

        if any(a['dni'] == dni for a in self._datos['alumnos']):
            return f"Error: Ya existe un alumno con el DNI {dni}."

        nuevo_alumno = {'dni': dni, 'nombre': nombre, 'apellido': apellido}
        self._datos['alumnos'].append(nuevo_alumno) 

        if self._guardar_y_actualizar():
            return f"Éxito: Alumno {nombre} {apellido} creado."
        else:
            return "Error: Alumno creado, pero falló la escritura al archivo JSON."

    def leer_alumnos(self) -> list:
        """
        Devuelve la lista completa de alumnos.
        :return: Lista de diccionarios de alumnos.
        """
        return self._datos['alumnos']

    def actualizar_alumno(self, dni_original: str, nuevo_nombre: str, nuevo_apellido: str) -> str:
        """
        Actualiza el nombre y apellido de un alumno existente.
        :return: Mensaje de estado (éxito o error).
        """
        for alumno in self._datos['alumnos']:
            if alumno['dni'] == dni_original:
                alumno['nombre'] = nuevo_nombre.strip().title()
                alumno['apellido'] = nuevo_apellido.strip().title()
                if self._guardar_y_actualizar():
                    return f"Éxito: Alumno con DNI {dni_original} actualizado."
                else:
                    return "Error: Actualización fallida al guardar en JSON."

        return f"Error: No se encontró alumno con DNI {dni_original}."

    def borrar_alumno(self, dni: str) -> str:
        """
        Elimina un alumno por DNI y también todos sus registros de asistencia.
        :return: Mensaje de estado (éxito o error).
        """
        alumnos_antes = len(self._datos['alumnos'])
        self._datos['alumnos'] = [a for a in self._datos['alumnos'] if a['dni'] != dni]
        alumnos_despues = len(self._datos['alumnos'])

        if alumnos_antes == alumnos_despues:
            return f"Error: No se encontró alumno con DNI {dni} para borrar."

        asistencias_antes = len([a for a in self._datos['asistencias'] if a['dni'] == dni])
        self._datos['asistencias'] = [
            a for a in self._datos['asistencias'] if a['dni'] != dni
        ]
        asistencias_borradas = asistencias_antes

        if self._guardar_y_actualizar():
            return (f"Éxito: Alumno con DNI {dni} borrado. "
                    f"Se eliminaron {asistencias_borradas} registros de asistencia.")
        else:
            return "Error: Borrado en memoria, pero falló la escritura al archivo JSON."

    def buscar_alumnos(self, termino: str) -> list:
        """
        Busca alumnos por nombre, apellido o DNI (búsqueda parcial).
        :return: Lista de alumnos que coinciden.
        """
        termino_lower = termino.strip().lower() 
        if not termino_lower:
            return [] 

        resultados = []
        for alumno in self._datos['alumnos']:
            if (termino_lower in alumno['nombre'].lower() or
                termino_lower in alumno['apellido'].lower() or
                termino_lower in alumno['dni'].lower()):
                resultados.append(alumno)

        return resultados

    # --- Lógica de Asistencia (CORRECCIÓN: Renombrado y Nuevas Funciones) ---

    def crear_asistencia(self, dni: str, fecha_str: str, estado: str) -> str:
        """
        CORRECCIÓN DE NOMBRE: Reemplaza a 'registrar_asistencia'.
        Registra la asistencia (Presente/Ausente) de un alumno en una fecha específica.
        :return: Mensaje de estado.
        """
        # 1. Validación del DNI: Debe existir el alumno.
        if not any(a['dni'] == dni for a in self._datos['alumnos']):
            return f"Error: No existe alumno con DNI {dni}."

        # 2. Validación de la Fecha: Formato 'dd/mm/aa'
        try:
            datetime.datetime.strptime(fecha_str, '%d/%m/%y')
        except ValueError:
            return "Error: Formato de fecha inválido. Use dd/mm/aa (ej: 01/11/24)."

        # 3. Validación de duplicado de Asistencia: No se puede registrar dos veces por día.
        if any(a['dni'] == dni and a['fecha'] == fecha_str for a in self._datos['asistencias']):
            return f"Error: La asistencia para el DNI {dni} en la fecha {fecha_str} ya fue registrada."

        # 4. Creación y Registro.
        nuevo_registro = {
            'dni': dni,
            'fecha': fecha_str,
            'estado': estado
        }
        self._datos['asistencias'].append(nuevo_registro)

        if self._guardar_y_actualizar():
            return f"Éxito: Asistencia de {dni} registrada como {estado} el {fecha_str}."
        else:
            return "Error: Registro de asistencia fallido al guardar en JSON."

    def leer_asistencias(self) -> list:
        """
        Devuelve la lista completa de registros de asistencias.
        :return: Lista de diccionarios de asistencias.
        """
        return self._datos['asistencias']
    
    def obtener_asistencias_por_dni(self, dni: str) -> list:
        """
        NUEVA FUNCIÓN: Obtiene todos los registros de asistencia para un DNI específico.
        :param dni: DNI del alumno.
        :return: Lista de registros de asistencia (fecha, estado).
        """
        return [a for a in self._datos['asistencias'] if a['dni'] == dni]

    def obtener_resumen_asistencia(self, dni: str) -> str:
        """
        NUEVA FUNCIÓN: Calcula el porcentaje de asistencia para un DNI.
        :param dni: DNI del alumno.
        :return: Cadena de texto con el resumen (ej: "Presente: 9/10 (90.0%)").
        """
        asistencias = self.obtener_asistencias_por_dni(dni)
        total_registros = len(asistencias)
        
        if total_registros == 0:
            return "Sin registros de asistencia."
        
        presentes = sum(1 for a in asistencias if a['estado'] == 'Presente')
        
        porcentaje = (presentes / total_registros) * 100
        
        return f"Presente: {presentes}/{total_registros} ({porcentaje:.1f}%)"

    # --- Lógica de Simulador ---

    def simular_alumnos(self, n: int) -> str:
        """
        Genera N alumnos de prueba con asistencias aleatorias.
        :return: Mensaje de estado.
        """
        if not isinstance(n, int) or n <= 0 or n > 1000:
            return "Error: La cantidad debe ser un número entero positivo (máx 1000)."

        alumnos_generados = 0
        asistencias_generadas = 0
        dias_simulacion = 5 
        hoy = datetime.datetime.now() 

        for _ in range(n):
            nombre = FAKE.first_name()
            apellido = FAKE.last_name()
            dni = f"{random.randint(10000000, 99999999)}{random.choice('TRWAGMYFPDXBNJZSQVHLCKE')}"

            if not any(a['dni'] == dni for a in self._datos['alumnos']):
                self._datos['alumnos'].append({'dni': dni, 'nombre': nombre, 'apellido': apellido})
                alumnos_generados += 1

                for i in range(dias_simulacion):
                    fecha = hoy - datetime.timedelta(days=i) 
                    fecha_str = fecha.strftime('%d/%m/%y') # Formato dd/mm/aa
                    estado = random.choice(['Presente', 'Ausente'])

                    self._datos['asistencias'].append({
                        'dni': dni,
                        'fecha': fecha_str,
                        'estado': estado
                    })
                    asistencias_generadas += 1

        if self._guardar_y_actualizar():
            return (f"Éxito: Simulador generó {alumnos_generados} alumnos y "
                    f"{asistencias_generadas} registros de asistencia.")
        else:
            return "Error: Simulador falló al guardar los datos generados en JSON."

    # --- Utilerías y Vistas para GUI ---

    def obtener_vista_asistencias(self) -> list:
        """
        Combina alumnos y asistencias en una vista tabular más legible para la GUI.
        :return: Lista de diccionarios (DNI, Nombre Completo, Fecha, Estado).
        """
        mapa_alumnos = {
            a['dni']: f"{a['nombre']} {a['apellido']}" for a in self._datos['alumnos']
        }

        vista = []
        for reg in self._datos['asistencias']:
            dni = reg['dni']
            nombre_completo = mapa_alumnos.get(dni, "Alumno no encontrado")
            vista.append({
                'dni': dni,
                'nombre_completo': nombre_completo,
                'fecha': reg['fecha'],
                'estado': reg['estado']
            })
        return vista