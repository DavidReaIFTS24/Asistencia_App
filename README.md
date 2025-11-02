# 📊 Sistema CRUD de Control de Asistencia

## 🌟 Resumen del Proyecto

Este proyecto es una **aplicación de escritorio (NO web)** desarrollada en Python que permite la gestión completa (CRUD) de alumnos y el registro de su asistencia. Los datos se almacenan de manera persistente en un archivo **JSON** local, con mecanismos de **copia de seguridad automática** para garantizar la integridad de los datos.

La aplicación utiliza **PySide6** para una interfaz gráfica moderna y amigable con un **menú lateral deslizable**, y **Matplotlib** en conjunto con **Pandas** para la generación de **cuatro gráficos de análisis** individuales y un **Dashboard combinado**. Sigue los principios de **Clean Code** con una clara separación de responsabilidades en módulos.

## ⚙️ Pasos de Instalación

### 1. Requisitos
* Python 3.10+ (compatible con Windows, Linux, macOS).

### 2. Entorno Virtual

Es **obligatorio** usar un entorno virtual (`venv`) para aislar las dependencias:

```bash
# Crear el entorno (ejecutar en la carpeta del proyecto)
python -m venv venv

# Activar el entorno (Windows)
.\venv\Scripts\activate

# Activar el entorno (Linux/macOS)
source venv/bin/activate