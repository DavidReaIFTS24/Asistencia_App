# graficos.py
import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime
import numpy as np

# Configuración de Matplotlib para español y mejor visualización
plt.style.use('ggplot')
plt.rcParams['figure.autolayout'] = True
plt.rcParams['axes.titlesize'] = 14
plt.rcParams['axes.labelsize'] = 12

# --- Funciones Generadoras de Gráficos ---

def grafico_asistencia_por_dia(datos: dict):
    """
    Genera un gráfico de barras mostrando la cantidad total de Presentes y Ausentes
    por fecha.

    :param datos: Diccionario de datos cargados.
    :return: Matplotlib Figure.
    """
    if not datos['asistencias']:
        fig, ax = plt.subplots(figsize=(10, 6))
        ax.text(0.5, 0.5, 'No hay datos de asistencia para mostrar.', 
                ha='center', va='center', fontsize=16)
        return fig
        
    df_asistencia = pd.DataFrame(datos['asistencias'])
    
    # 1. Agrupar por fecha y estado
    df_agrupado = df_asistencia.groupby(['fecha', 'estado']).size().unstack(fill_value=0)

    # 2. Convertir la fecha a formato de datetime para ordenar
    df_agrupado.index = pd.to_datetime(df_agrupado.index, format='%d/%m/%y')
    df_agrupado = df_agrupado.sort_index()
    df_agrupado.index = df_agrupado.index.strftime('%d/%m/%y') # Volver a string para la gráfica

    fig, ax = plt.subplots(figsize=(12, 6))
    
    # Graficar
    df_agrupado[['Presente', 'Ausente']].plot(
        kind='bar', 
        ax=ax, 
        color={'Presente': '#4CAF50', 'Ausente': '#F44336'},
        rot=45
    )

    ax.set_title('Asistencia por Día (Presentes vs. Ausentes)')
    ax.set_xlabel('Fecha')
    ax.set_ylabel('Cantidad de Alumnos')
    ax.legend(title='Estado')
    plt.tight_layout()
    return fig

def grafico_asistencia_por_alumno(datos: dict):
    """
    Genera un gráfico de barras horizontales mostrando el porcentaje de presencia
    para cada alumno.

    :param datos: Diccionario de datos cargados.
    :return: Matplotlib Figure.
    """
    if not datos['asistencias']:
        fig, ax = plt.subplots(figsize=(10, 6))
        ax.text(0.5, 0.5, 'No hay datos de asistencia para mostrar.', 
                ha='center', va='center', fontsize=16)
        return fig
        
    df_asistencia = pd.DataFrame(datos['asistencias'])
    df_alumnos = pd.DataFrame(datos['alumnos']).set_index('dni')

    # 1. Contar asistencias por DNI
    df_conteo = df_asistencia.groupby('dni')['estado'].value_counts().unstack(fill_value=0)
    
    # 2. Calcular porcentaje de presencia
    df_conteo['Total'] = df_conteo.sum(axis=1)
    df_conteo['% Presente'] = (df_conteo['Presente'] / df_conteo['Total']) * 100

    # 3. Combinar con nombres de alumnos
    df_porcentaje = df_alumnos.join(df_conteo).fillna(0)
    df_porcentaje['Nombre Completo'] = df_porcentaje['nombre'] + ' ' + df_porcentaje['apellido']
    df_porcentaje = df_porcentaje.sort_values(by='% Presente', ascending=False)
    
    # Limitar a los top 20 para visualización si hay muchos
    if len(df_porcentaje) > 20:
        df_porcentaje = df_porcentaje.head(20)

    fig, ax = plt.subplots(figsize=(12, 8))
    
    # GRAFICAR: CORRECCIÓN APLICADA: 
    # Usamos el argumento 'cmap' (colormap) de Pandas en lugar de 'color'
    df_porcentaje['% Presente'].plot(
        kind='barh', 
        ax=ax, 
        cmap='cool', # <--- CORRECCIÓN CLAVE
        legend=False
    )
    
    # Etiquetas de alumnos en el eje Y
    ax.set_yticklabels(df_porcentaje['Nombre Completo'])
    
    ax.set_title('Porcentaje de Asistencia por Alumno (Top 20)')
    ax.set_xlabel('Porcentaje de Presencia (%)')
    ax.set_ylabel('Alumno')
    plt.gca().invert_yaxis() # Invierte el eje Y para que el mejor esté arriba
    plt.tight_layout()
    return fig

def grafico_tendencia_semanal(datos: dict):
    """
    Genera un gráfico de líneas mostrando la asistencia promedio por día de la semana.

    :param datos: Diccionario de datos cargados.
    :return: Matplotlib Figure.
    """
    if not datos['asistencias']:
        fig, ax = plt.subplots(figsize=(10, 6))
        ax.text(0.5, 0.5, 'No hay datos de asistencia para mostrar.', 
                ha='center', va='center', fontsize=16)
        return fig
        
    df = pd.DataFrame(datos['asistencias'])
    
    # 1. Convertir fecha y mapear estado
    df['fecha_dt'] = pd.to_datetime(df['fecha'], format='%d/%m/%y')
    df['Presente_Binario'] = df['estado'].apply(lambda x: 1 if x == 'Presente' else 0)
    df['Dia_Semana'] = df['fecha_dt'].dt.day_name(locale='es_ES') # Nombre del día

    # 2. Calcular la asistencia promedio por día de la semana
    # Usamos el número del día para asegurar el orden (Lunes=0, Domingo=6)
    df['Dia_Numero'] = df['fecha_dt'].dt.dayofweek
    df_semanal = df.groupby(['Dia_Numero', 'Dia_Semana'])['Presente_Binario'].mean() * 100
    df_semanal = df_semanal.reset_index().sort_values('Dia_Numero')

    fig, ax = plt.subplots(figsize=(10, 6))
    
    # Graficar
    ax.plot(df_semanal['Dia_Semana'], df_semanal['Presente_Binario'], marker='o', linestyle='-', color='#00BCD4')

    ax.set_title('Tendencia de Asistencia: Promedio por Día de la Semana')
    ax.set_xlabel('Día de la Semana')
    ax.set_ylabel('Promedio de Presencia (%)')
    ax.set_ylim(0, 100)
    ax.grid(True)
    plt.tight_layout()
    return fig

def grafico_distribucion_porcentaje(datos: dict):
    """
    Genera un histograma de la distribución de los porcentajes de asistencia de los alumnos.

    :param datos: Diccionario de datos cargados.
    :return: Matplotlib Figure.
    """
    if not datos['asistencias']:
        fig, ax = plt.subplots(figsize=(10, 6))
        ax.text(0.5, 0.5, 'No hay datos de asistencia para mostrar.', 
                ha='center', va='center', fontsize=16)
        return fig

    df_asistencia = pd.DataFrame(datos['asistencias'])

    # Contar asistencias por DNI
    df_conteo = df_asistencia.groupby('dni')['estado'].value_counts().unstack(fill_value=0)
    
    # Calcular porcentaje de presencia
    df_conteo['Total'] = df_conteo.sum(axis=1)
    df_conteo['% Presente'] = (df_conteo['Presente'] / df_conteo['Total']) * 100
    
    # Rellenar alumnos que no tienen asistencias (si hubiera)
    df_alumnos = pd.DataFrame(datos['alumnos'])
    df_final = df_alumnos.set_index('dni').join(df_conteo[['% Presente']]).fillna(0)

    fig, ax = plt.subplots(figsize=(10, 6))
    
    # Graficar Histograma
    ax.hist(df_final['% Presente'], bins=10, edgecolor='black', color='#FF9800', alpha=0.7)

    ax.set_title('Distribución del Porcentaje de Asistencia de Alumnos')
    ax.set_xlabel('Porcentaje de Presencia (%)')
    ax.set_ylabel('Cantidad de Alumnos')
    ax.set_xticks(np.arange(0, 101, 10))
    plt.tight_layout()
    return fig