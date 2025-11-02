# main.py

import sys
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
    QPushButton, QStackedWidget, QLabel, QLineEdit, QTableWidget, 
    QTableWidgetItem, QMessageBox, QHeaderView, QGridLayout, QGroupBox,
    QComboBox, QDateEdit, QRadioButton, QButtonGroup, QScrollArea
)
from PySide6.QtCore import Qt, QSize, QDate, QLocale
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
import matplotlib.pyplot as plt
from logica_negocio import ControlAsistencia # Importa la lógica de negocio
from graficos import (
    grafico_asistencia_por_dia, 
    grafico_asistencia_por_alumno, 
    grafico_tendencia_semanal, 
    grafico_distribucion_porcentaje
)

# --- Widgets Personalizados para la GUI ---

class GraficoWidget(QWidget):
    """
    Widget reusable para mostrar cualquier figura de Matplotlib.
    """
    def __init__(self, control_asistencia, funcion_generadora, titulo="Gráfico"):
        super().__init__()
        self.control_asistencia = control_asistencia
        self.funcion_generadora = funcion_generadora
        
        self.figura = plt.figure()
        self.canvas = FigureCanvas(self.figura)
        
        self.layout = QVBoxLayout(self)
        
        # Etiqueta de título
        self.titulo_label = QLabel(titulo)
        self.titulo_label.setAlignment(Qt.AlignCenter)
        self.titulo_label.setStyleSheet("font-size: 18px; font-weight: bold;")
        self.layout.addWidget(self.titulo_label)

        self.layout.addWidget(self.canvas)

        # Botón de Actualizar
        self.btn_actualizar = QPushButton("Actualizar Gráfico")
        self.btn_actualizar.clicked.connect(self.actualizar_grafico)
        self.layout.addWidget(self.btn_actualizar)

        self.actualizar_grafico()


    def actualizar_grafico(self):
        """Actualiza el gráfico actual en el canvas."""
        
        if self.figura:
            plt.close(self.figura) 
        
        self.figura = self.funcion_generadora(self.control_asistencia._datos)
        self.canvas.figure = self.figura
        self.canvas.draw()


class DashboardWidget(QWidget):
    """
    Muestra los gráficos principales y KPIs en un solo panel.
    """
    def __init__(self, control_asistencia):
        super().__init__()
        self.control_asistencia = control_asistencia
        self.layout = QVBoxLayout(self)
        
        self.titulo_label = QLabel("📊 Dashboard de Asistencia")
        self.titulo_label.setAlignment(Qt.AlignCenter)
        self.titulo_label.setStyleSheet("font-size: 24px; font-weight: bold; margin-bottom: 10px;")
        self.layout.addWidget(self.titulo_label)

        # Contenedor de KPIs (resumen)
        self.kpi_layout = QHBoxLayout()
        self.kpi_label_alumnos = QLabel("Total Alumnos: 0")
        self.kpi_label_asistencias = QLabel("Total Registros: 0")
        self.kpi_label_alumnos.setStyleSheet("font-size: 16px; padding: 10px; border: 1px solid lightgray;")
        self.kpi_label_asistencias.setStyleSheet("font-size: 16px; padding: 10px; border: 1px solid lightgray;")
        self.kpi_layout.addWidget(self.kpi_label_alumnos)
        self.kpi_layout.addWidget(self.kpi_label_asistencias)
        self.layout.addLayout(self.kpi_layout)

        # Contenedor de Gráficos (muestra G2 y G4)
        self.graficos_layout = QHBoxLayout()
        
        # G2: Porcentaje por Alumno (en el dashboard)
        self.grafico_g2 = GraficoWidget(
            control_asistencia, 
            grafico_asistencia_por_alumno, 
            titulo="G2: Porcentaje por Alumno"
        )
        self.graficos_layout.addWidget(self.grafico_g2)

        # G4: Distribución de Porcentaje (en el dashboard)
        self.grafico_g4 = GraficoWidget(
            control_asistencia, 
            grafico_distribucion_porcentaje, 
            titulo="G4: Distribución %"
        )
        self.graficos_layout.addWidget(self.grafico_g4)

        self.layout.addLayout(self.graficos_layout)
        
        # Botón de Actualizar Dashboard
        self.btn_actualizar = QPushButton("Actualizar Dashboard")
        self.btn_actualizar.clicked.connect(self.actualizar_dashboard)
        self.layout.addWidget(self.btn_actualizar)
        
        self.actualizar_dashboard()

    def actualizar_kpis(self):
        """Actualiza las etiquetas de resumen (KPIs)."""
        datos = self.control_asistencia.leer_alumnos()
        asistencias = self.control_asistencia.leer_asistencias()
        
        self.kpi_label_alumnos.setText(f"Total Alumnos: {len(datos)}")
        self.kpi_label_asistencias.setText(f"Total Registros: {len(asistencias)}")


    def actualizar_dashboard(self):
        """Actualiza los KPIs y los gráficos del dashboard."""
        self.actualizar_kpis()
        self.grafico_g2.actualizar_grafico()
        self.grafico_g4.actualizar_grafico()

# --- Implementación CRUD de Alumnos ---

class AlumnosWidget(QWidget):
    """
    Vista para gestionar (CRUD) la lista de alumnos.
    """
    def __init__(self, control_asistencia, main_window):
        super().__init__()
        self.control_asistencia = control_asistencia
        self.main_window = main_window
        self.layout = QVBoxLayout(self)
        self.setObjectName("Alumnos") 

        self.titulo_label = QLabel("📚 Gestión de Alumnos (CRUD)")
        self.titulo_label.setStyleSheet("font-size: 24px; font-weight: bold; margin-bottom: 15px;")
        self.titulo_label.setAlignment(Qt.AlignCenter)
        self.layout.addWidget(self.titulo_label)

        # 1. Formulario de Entrada
        self.form_box = QGroupBox("Datos del Alumno")
        self.form_layout = QGridLayout()
        
        self.input_dni = QLineEdit()
        self.input_nombre = QLineEdit()
        self.input_apellido = QLineEdit()

        self.form_layout.addWidget(QLabel("DNI:"), 0, 0)
        self.form_layout.addWidget(self.input_dni, 0, 1)
        self.form_layout.addWidget(QLabel("Nombre:"), 1, 0)
        self.form_layout.addWidget(self.input_nombre, 1, 1)
        self.form_layout.addWidget(QLabel("Apellido:"), 2, 0)
        self.form_layout.addWidget(self.input_apellido, 2, 1)

        self.btn_guardar = QPushButton("➕ Agregar Alumno")
        self.btn_eliminar = QPushButton("🗑️ Eliminar Seleccionado")
        self.btn_guardar.clicked.connect(self._agregar_alumno)
        self.btn_eliminar.clicked.connect(self._eliminar_alumno)
        
        self.btn_layout = QHBoxLayout()
        self.btn_layout.addWidget(self.btn_guardar)
        self.btn_layout.addWidget(self.btn_eliminar)
        
        self.form_layout.addLayout(self.btn_layout, 3, 0, 1, 2)
        self.form_box.setLayout(self.form_layout)
        self.layout.addWidget(self.form_box)

        # 2. Tabla de Alumnos
        self.tabla = QTableWidget()
        self.tabla.setColumnCount(3)
        self.tabla.setHorizontalHeaderLabels(["DNI", "Nombre", "Apellido"])
        self.tabla.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.layout.addWidget(self.tabla)
        
    def _limpiar_inputs(self):
        """Limpia los campos del formulario."""
        self.input_dni.clear()
        self.input_nombre.clear()
        self.input_apellido.clear()

    def _agregar_alumno(self):
        """Agrega un nuevo alumno a la lógica de negocio y recarga la tabla. (CORRECCIÓN: usar crear_alumno)"""
        dni = self.input_dni.text().strip()
        nombre = self.input_nombre.text().strip()
        apellido = self.input_apellido.text().strip()
        
        if not dni or not nombre or not apellido:
            QMessageBox.warning(self.main_window, "Faltan Datos", "Todos los campos son obligatorios.")
            return

        # CORRECCIÓN CLAVE: Usar 'crear_alumno'
        try:
            resultado = self.control_asistencia.crear_alumno(dni, nombre, apellido)
        except AttributeError:
            QMessageBox.critical(self.main_window, "Error de Lógica", "Método 'crear_alumno' no encontrado en ControlAsistencia. Verifica logica_negocio.py.")
            return

        if resultado.startswith("Éxito"):
            QMessageBox.information(self.main_window, "Éxito", resultado)
            self._limpiar_inputs()
            self.cargar_tabla()
            self.main_window._actualizar_dashboard_si_visible()
        else:
            QMessageBox.critical(self.main_window, "Error", resultado)

    def _eliminar_alumno(self):
        """Elimina el alumno seleccionado de la tabla. (CORRECCIÓN: usar borrar_alumno)"""
        fila_seleccionada = self.tabla.currentRow()
        
        if fila_seleccionada < 0:
            QMessageBox.warning(self.main_window, "Selección", "Por favor, selecciona un alumno para eliminar.")
            return
            
        dni_item = self.tabla.item(fila_seleccionada, 0)
        dni = dni_item.text() if dni_item else None
        
        if not dni:
            QMessageBox.critical(self.main_window, "Error", "No se pudo obtener el DNI del alumno seleccionado.")
            return
            
        confirmacion = QMessageBox.question(self.main_window, 
                                            "Confirmar Eliminación", 
                                            f"¿Estás seguro de eliminar al alumno con DNI: {dni}?",
                                            QMessageBox.Yes | QMessageBox.No)

        if confirmacion == QMessageBox.Yes:
            # CORRECCIÓN CLAVE: Usar 'borrar_alumno' (o el nombre de tu método de eliminación)
            try:
                resultado = self.control_asistencia.borrar_alumno(dni)
            except AttributeError:
                QMessageBox.critical(self.main_window, "Error de Lógica", "Método 'borrar_alumno' no encontrado en ControlAsistencia. Verifica logica_negocio.py.")
                return

            if resultado.startswith("Éxito"):
                QMessageBox.information(self.main_window, "Éxito", resultado)
                self.cargar_tabla()
                self.main_window._actualizar_dashboard_si_visible()
            else:
                QMessageBox.critical(self.main_window, "Error", resultado)


    def cargar_tabla(self):
        """Carga los datos de alumnos desde la lógica de negocio a la tabla."""
        alumnos = self.control_asistencia.leer_alumnos()
        self.tabla.setRowCount(len(alumnos))
        
        for i, alumno in enumerate(alumnos):
            self.tabla.setItem(i, 0, QTableWidgetItem(alumno['dni']))
            self.tabla.setItem(i, 1, QTableWidgetItem(alumno['nombre']))
            self.tabla.setItem(i, 2, QTableWidgetItem(alumno['apellido']))
        
        self.main_window._actualizar_dashboard_si_visible()


# --- Implementación Asistencias (ACTUALIZADA) ---

class AsistenciasWidget(QWidget):
    """
    Vista para registrar la asistencia diaria de los alumnos y MOSTRAR el historial completo.
    """
    def __init__(self, control_asistencia, main_window):
        super().__init__()
        self.control_asistencia = control_asistencia
        self.main_window = main_window
        self.layout = QVBoxLayout(self)
        self.setObjectName("Asistencias")

        self.titulo_label = QLabel("📝 Registro y Historial de Asistencias")
        self.titulo_label.setStyleSheet("font-size: 24px; font-weight: bold; margin-bottom: 15px;")
        self.titulo_label.setAlignment(Qt.AlignCenter)
        self.layout.addWidget(self.titulo_label)

        # 1. Formulario de Registro
        self.form_box = QGroupBox("Registrar Asistencia")
        self.form_layout = QGridLayout()

        self.combo_dni = QComboBox()
        self.date_input = QDateEdit(calendarPopup=True)
        self.date_input.setDate(QDate.currentDate())
        self.date_input.setLocale(QLocale(QLocale.Spanish, QLocale.Argentina)) # Formato dd/MM/yyyy

        self.radio_presente = QRadioButton("Presente")
        self.radio_ausente = QRadioButton("Ausente")
        self.radio_presente.setChecked(True) # Por defecto

        self.estado_group = QButtonGroup(self)
        self.estado_group.addButton(self.radio_presente)
        self.estado_group.addButton(self.radio_ausente)
        
        estado_layout = QHBoxLayout()
        estado_layout.addWidget(self.radio_presente)
        estado_layout.addWidget(self.radio_ausente)

        self.form_layout.addWidget(QLabel("Alumno (DNI):"), 0, 0)
        self.form_layout.addWidget(self.combo_dni, 0, 1)
        self.form_layout.addWidget(QLabel("Fecha:"), 1, 0)
        self.form_layout.addWidget(self.date_input, 1, 1)
        self.form_layout.addWidget(QLabel("Estado:"), 2, 0)
        self.form_layout.addLayout(estado_layout, 2, 1)

        self.btn_registrar = QPushButton("✅ Registrar Asistencia")
        self.btn_registrar.clicked.connect(self._registrar_asistencia)
        self.form_layout.addWidget(self.btn_registrar, 3, 0, 1, 2)

        self.form_box.setLayout(self.form_layout)
        self.layout.addWidget(self.form_box)

        # 2. Historial de Asistencias (¡NUEVO BLOQUE!)
        self.historial_box = QGroupBox("Historial Completo de Asistencias")
        self.historial_layout = QVBoxLayout(self.historial_box)
        
        self.tabla_historial = QTableWidget()
        self.tabla_historial.setColumnCount(4)
        self.tabla_historial.setHorizontalHeaderLabels(["DNI", "Alumno", "Fecha", "Estado"])
        self.tabla_historial.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        
        self.historial_layout.addWidget(self.tabla_historial)
        self.layout.addWidget(self.historial_box)
        
        self.layout.addStretch()
    
    def cargar_alumnos_combo(self):
        """Carga los DNI y nombres en el QComboBox."""
        alumnos = self.control_asistencia.leer_alumnos()
        self.combo_dni.clear()
        
        if not alumnos:
            self.combo_dni.addItem("No hay alumnos registrados")
            self.combo_dni.setEnabled(False)
            self.btn_registrar.setEnabled(False)
            return

        self.combo_dni.setEnabled(True)
        self.btn_registrar.setEnabled(True)
        for alumno in alumnos:
            self.combo_dni.addItem(f"{alumno['dni']} - {alumno['nombre']} {alumno['apellido']}", alumno['dni'])

    def _registrar_asistencia(self):
        """
        Registra la asistencia en la lógica de negocio y ACTUALIZA la tabla.
        """
        dni = self.combo_dni.currentData()
        fecha_str = self.date_input.date().toString("dd/MM/yy") # Formato compatible con logica_negocio.py
        
        if not dni:
            QMessageBox.warning(self.main_window, "Error", "Selecciona un alumno o registra uno primero.")
            return

        estado = "Presente" if self.radio_presente.isChecked() else "Ausente"
        
        try:
            # Asumo que tienes un método para crear asistencia en logica_negocio.py
            resultado = self.control_asistencia.crear_asistencia(dni, fecha_str, estado)
        except AttributeError:
            QMessageBox.critical(self.main_window, "Error de Lógica", "Método 'crear_asistencia' no encontrado en ControlAsistencia. Verifica logica_negocio.py.")
            return

        if resultado.startswith("Éxito"):
            QMessageBox.information(self.main_window, "Éxito", resultado)
            self.cargar_tabla_historial() # <-- ¡Llamada para actualizar el historial!
            self.main_window._actualizar_dashboard_si_visible() # Actualiza los gráficos
        else:
            QMessageBox.critical(self.main_window, "Error", resultado)
    
    def cargar_tabla_historial(self):
        """
        NUEVA FUNCIÓN: Carga todos los registros de asistencia en la tabla.
        """
        try:
            # Usa el método del logica_negocio que combina datos de alumnos y asistencias
            vista_asistencias = self.control_asistencia.obtener_vista_asistencias() 
        except AttributeError:
            QMessageBox.critical(self.main_window, "Error de Lógica", "Método 'obtener_vista_asistencias' no encontrado. Verifica logica_negocio.py.")
            return
            
        self.tabla_historial.setRowCount(len(vista_asistencias))
        
        for i, registro in enumerate(vista_asistencias):
            self.tabla_historial.setItem(i, 0, QTableWidgetItem(registro['dni']))
            self.tabla_historial.setItem(i, 1, QTableWidgetItem(registro['nombre_completo']))
            self.tabla_historial.setItem(i, 2, QTableWidgetItem(registro['fecha']))
            self.tabla_historial.setItem(i, 3, QTableWidgetItem(registro['estado']))


# --- Implementación Búsqueda ---

class BusquedaWidget(QWidget):
    """
    Vista para buscar un alumno por DNI y mostrar sus datos y un resumen de asistencia.
    """
    def __init__(self, control_asistencia, main_window):
        super().__init__()
        self.control_asistencia = control_asistencia
        self.main_window = main_window
        self.layout = QVBoxLayout(self)
        self.setObjectName("Búsqueda")

        self.titulo_label = QLabel("🔎 Búsqueda de Alumnos")
        self.titulo_label.setStyleSheet("font-size: 24px; font-weight: bold; margin-bottom: 15px;")
        self.titulo_label.setAlignment(Qt.AlignCenter)
        self.layout.addWidget(self.titulo_label)

        # 1. Barra de Búsqueda
        self.search_layout = QHBoxLayout()
        self.input_dni = QLineEdit()
        self.input_dni.setPlaceholderText("Introduce el DNI del alumno")
        self.btn_buscar = QPushButton("Buscar")
        self.btn_buscar.clicked.connect(self._buscar_alumno)

        self.search_layout.addWidget(QLabel("DNI:"))
        self.search_layout.addWidget(self.input_dni)
        self.search_layout.addWidget(self.btn_buscar)
        self.layout.addLayout(self.search_layout)

        # 2. Área de Resultados
        self.resultados_box = QGroupBox("Resultados")
        self.resultados_layout = QVBoxLayout(self.resultados_box)
        
        self.label_datos = QLabel("Datos del Alumno: N/A")
        self.label_resumen = QLabel("Resumen Asistencia: N/A")
        self.tabla_asistencias = QTableWidget()
        self.tabla_asistencias.setColumnCount(2)
        self.tabla_asistencias.setHorizontalHeaderLabels(["Fecha", "Estado"])
        self.tabla_asistencias.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.tabla_asistencias.setFixedHeight(250)
        
        self.resultados_layout.addWidget(self.label_datos)
        self.resultados_layout.addWidget(self.label_resumen)
        self.resultados_layout.addWidget(self.tabla_asistencias)
        
        self.layout.addWidget(self.resultados_box)
        self.layout.addStretch()


    def _buscar_alumno(self):
        """Busca el alumno por DNI y actualiza la información."""
        dni = self.input_dni.text().strip()
        
        if not dni:
            QMessageBox.warning(self.main_window, "Entrada Invalida", "Por favor, introduce un DNI.")
            return

        # 1. Buscar alumno
        alumnos = self.control_asistencia.leer_alumnos()
        alumno_data = next((a for a in alumnos if a['dni'] == dni), None)

        if not alumno_data:
            self.label_datos.setText(f"Datos del Alumno: No encontrado (DNI: {dni})")
            self.label_resumen.setText("Resumen Asistencia: N/A")
            self.tabla_asistencias.setRowCount(0)
            QMessageBox.information(self.main_window, "Búsqueda", "Alumno no encontrado.")
            return

        # 2. Mostrar datos del alumno
        self.label_datos.setText(f"Datos del Alumno: {alumno_data['nombre']} {alumno_data['apellido']} (DNI: {alumno_data['dni']})")

        # 3. Calcular y mostrar asistencia
        try:
            asistencias_alumno = self.control_asistencia.obtener_asistencias_por_dni(dni) # Asumo que este método existe
            resumen = self.control_asistencia.obtener_resumen_asistencia(dni) # Asumo este método
        except AttributeError as e:
            QMessageBox.critical(self.main_window, "Error de Lógica", f"Método de búsqueda faltante en ControlAsistencia: {e}. Verifica logica_negocio.py.")
            return
            
        self.label_resumen.setText(f"Resumen Asistencia: {resumen}")

        # 4. Llenar tabla de asistencias
        self.tabla_asistencias.setRowCount(len(asistencias_alumno))
        for i, reg in enumerate(asistencias_alumno):
            self.tabla_asistencias.setItem(i, 0, QTableWidgetItem(reg['fecha']))
            self.tabla_asistencias.setItem(i, 1, QTableWidgetItem(reg['estado']))

    def cargar_vista(self):
        """Método llamado al entrar a la vista (limpia el formulario)."""
        self.input_dni.clear()
        self.label_datos.setText("Datos del Alumno: N/A")
        self.label_resumen.setText("Resumen Asistencia: N/A")
        self.tabla_asistencias.setRowCount(0)

# --- Implementación Simulador (REINTEGRADA) ---

class SimuladorWidget(QWidget):
    """
    Vista para generar datos de prueba.
    """
    def __init__(self, control_asistencia, main_window):
        super().__init__()
        self.control_asistencia = control_asistencia
        self.main_window = main_window # Referencia a la ventana principal para mensajes
        self.layout = QVBoxLayout(self)
        self.setObjectName("Simulador")

        self.titulo = QLabel("Simulador de Generación de Datos")
        self.titulo.setStyleSheet("font-size: 18px; font-weight: bold; margin-bottom: 15px;")
        self.layout.addWidget(self.titulo)

        # Input y Botón
        self.h_layout = QHBoxLayout()
        self.h_layout.addWidget(QLabel("Cantidad de alumnos a generar (N):"))
        self.input_n = QLineEdit("10")
        self.input_n.setFixedWidth(100)
        self.h_layout.addWidget(self.input_n)
        
        self.btn_generar = QPushButton("🧪 Generar Datos")
        self.btn_generar.clicked.connect(self._generar_datos)
        self.h_layout.addWidget(self.btn_generar)
        self.h_layout.addStretch() # Empuja los elementos a la izquierda

        self.layout.addLayout(self.h_layout)
        self.layout.addStretch()

    def _generar_datos(self):
        """Ejecuta la simulación de datos y muestra el resultado."""
        try:
            n = int(self.input_n.text())
            
            # La lógica de negocio maneja la simulación y el guardado
            resultado = self.control_asistencia.simular_alumnos(n)
            
            # Muestra el resultado
            if resultado.startswith("Éxito"):
                QMessageBox.information(self.main_window, "Simulación Exitosa", resultado)
                self.main_window._actualizar_dashboard_si_visible() # Actualizar KPIs/Gráficos
            else:
                QMessageBox.critical(self.main_window, "Error de Simulación", resultado)
                
        except ValueError:
            QMessageBox.critical(self.main_window, "Error de Entrada", "Por favor, introduce un número entero válido.")
        except Exception as e:
            QMessageBox.critical(self.main_window, "Error Crítico", f"Ocurrió un error inesperado: {e}")

# --- Ventana Principal (ACTUALIZADA) ---

class MainWindow(QMainWindow):
    """
    Ventana principal de la aplicación.
    Contiene el menú lateral y el StackedWidget para las vistas.
    """
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Control de Asistencia - IFTS 24")
        self.setMinimumSize(QSize(1000, 700))

        self.control_asistencia = ControlAsistencia()

        # Contenedor Central
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        self.main_layout = QHBoxLayout(self.central_widget)

        # 1. Menú Lateral
        self.menu_widget = QWidget()
        self.menu_widget.setFixedWidth(200)
        self.menu_layout = QVBoxLayout(self.menu_widget)
        self.menu_layout.setContentsMargins(5, 5, 5, 5)

        self.menu_layout.addWidget(QLabel("--- Menú ---"))
        
        # 2. Área de Contenido (StackedWidget)
        self.stacked_widget = QStackedWidget()

        # 3. Definición de Vistas y Creación de Botones

        # Lista de vistas
        self.vistas_map = {
            # Vistas funcionales
            "Dashboard": DashboardWidget(self.control_asistencia),
            "Alumnos": AlumnosWidget(self.control_asistencia, self),
            "Asistencias": AsistenciasWidget(self.control_asistencia, self),
            "Búsqueda": BusquedaWidget(self.control_asistencia, self),
            "Simulador": SimuladorWidget(self.control_asistencia, self),
            
            # Gráficos
            "G1: Asistencia por Día": GraficoWidget(self.control_asistencia, grafico_asistencia_por_dia, "G1: Asistencia por Día"),
            "G2: Porcentaje por Alumno": GraficoWidget(self.control_asistencia, grafico_asistencia_por_alumno, "G2: Porcentaje por Alumno"),
            "G3: Tendencia Semanal": GraficoWidget(self.control_asistencia, grafico_tendencia_semanal, "G3: Tendencia Semanal"),
            "G4: Distribución %": GraficoWidget(self.control_asistencia, grafico_distribucion_porcentaje, "G4: Distribución %"),
        }
        
        # Llenar el StackedWidget y crear botones
        for nombre_vista, vista in self.vistas_map.items():
            self.stacked_widget.addWidget(vista)
            
            btn = QPushButton(nombre_vista)
            btn.clicked.connect(lambda checked, n=nombre_vista: self._mostrar_vista(n)) 
            self.menu_layout.addWidget(btn)
        
        self.menu_layout.addStretch() 

        # 4. Ensamblar el Layout Principal
        self.main_layout.addWidget(self.menu_widget)
        self.main_layout.addWidget(self.stacked_widget)
        
        self._mostrar_vista("Dashboard")

    def _actualizar_dashboard_si_visible(self):
        """Busca el dashboard y lo actualiza (KPIs y Gráficos)."""
        # Itera sobre los valores de self.vistas_map para encontrar el Dashboard
        for widget in self.vistas_map.values():
            if isinstance(widget, DashboardWidget):
                widget.actualizar_dashboard()
                break


    def _mostrar_vista(self, nombre_vista: str):
        """Cambia la vista activa y actualiza si es un widget de datos o un gráfico."""
        
        widget = self.vistas_map.get(nombre_vista)
        if widget is None:
            print(f"Error: Vista '{nombre_vista}' no encontrada en el mapa.")
            return
            
        indice = self.stacked_widget.indexOf(widget)

        if indice != -1:
            self.stacked_widget.setCurrentIndex(indice)
            
            # Forzar la actualización/carga de datos
            if isinstance(widget, GraficoWidget):
                widget.actualizar_grafico()
            
            elif isinstance(widget, DashboardWidget):
                widget.actualizar_dashboard()
                
            elif isinstance(widget, AlumnosWidget):
                widget.cargar_tabla() 
            
            elif isinstance(widget, AsistenciasWidget):
                widget.cargar_alumnos_combo() 
                widget.cargar_tabla_historial() # <-- ¡NUEVA LLAMADA DE ACTUALIZACIÓN!
            
            elif isinstance(widget, BusquedaWidget):
                widget.cargar_vista() 


if __name__ == '__main__':
    
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())