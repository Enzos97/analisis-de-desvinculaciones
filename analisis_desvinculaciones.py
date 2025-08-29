import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

# Configuración de estilo
plt.style.use('default')
sns.set_palette("husl")

# Leer los datos
def cargar_datos(archivo_excel):
    # Cargar las hojas
    df_desvinculaciones = pd.read_excel(archivo_excel, sheet_name='Row data')
    df_rangos = pd.read_excel(archivo_excel, sheet_name='Rangos')
    df_managers = pd.read_excel(archivo_excel, sheet_name='Managers')
    
    return df_desvinculaciones, df_rangos, df_managers

# Limpiar y transformar datos
def limpiar_datos(df_desvinculaciones, df_rangos, df_managers):
    # Convertir fechas
    df_desvinculaciones['Fecha comienzo'] = pd.to_datetime(df_desvinculaciones['Fecha comienzo'])
    df_desvinculaciones['Fecha fin'] = pd.to_datetime(df_desvinculaciones['Fecha fin'])
    
    # Calcular duración de empleo en meses
    df_desvinculaciones['Duración (meses)'] = ((df_desvinculaciones['Fecha fin'] - df_desvinculaciones['Fecha comienzo']).dt.days / 30).round(1)
    
    # Extraer año de desvinculación
    df_desvinculaciones['Año desvinculación'] = df_desvinculaciones['Fecha fin'].dt.year
    
    # Convertir SI/NO a booleano
    df_desvinculaciones['Realizo Cursos'] = df_desvinculaciones['Realizo Cursos'].map({'SI': True, 'NO': False})
    
    # Unir con información de managers
    df_managers['Nombre Manager'] = df_managers['Nombre'] + ' ' + df_managers['Apellido']
    df_desvinculaciones = df_desvinculaciones.merge(
        df_managers[['Id', 'Nombre Manager']], 
        left_on='Manager', 
        right_on='Id', 
        how='left'
    )
    
    # Calcular brecha salarial (diferencia entre rango actual y rango de competencia)
    # Primero, crear un mapeo de rangos a valores numéricos
    rango_orden = {f'Rango {i}': i for i in range(1, 11)}
    df_desvinculaciones['Valor RS'] = df_desvinculaciones['Rango Salarial'].map(rango_orden)
    df_desvinculaciones['Valor RS competencia'] = df_desvinculaciones['RS competencia'].map(rango_orden)
    df_desvinculaciones['Brecha salarial'] = df_desvinculaciones['Valor RS competencia'] - df_desvinculaciones['Valor RS']
    
    return df_desvinculaciones

# Análisis exploratorio
def analizar_datos(df):
    resultados = {}
    
    # 1. Desvinculaciones por área
    resultados['por_area'] = df['Area'].value_counts()
    
    # 2. Desvinculaciones por año
    resultados['por_año'] = df['Año desvinculación'].value_counts().sort_index()
    
    # 3. Duración promedio por área
    resultados['duracion_por_area'] = df.groupby('Area')['Duración (meses)'].mean().sort_values(ascending=False)
    
    # 4. Tasa de finalización de cursos por área
    resultados['cursos_por_area'] = df.groupby('Area')['Realizo Cursos'].mean().sort_values(ascending=False)
    
    # 5. Desvinculaciones por grupo de reclutamiento
    resultados['por_grupo'] = df['Grupo recruitment'].value_counts()
    
    # 6. Brecha salarial promedio por área
    resultados['brecha_por_area'] = df.groupby('Area')['Brecha salarial'].mean().sort_values(ascending=False)
    
    # 7. Desvinculaciones por manager (porcentaje)
    desvinculaciones_por_manager = df['Nombre Manager'].value_counts()
    total_desvinculaciones = len(df)
    resultados['por_manager_porcentaje'] = (desvinculaciones_por_manager / total_desvinculaciones * 100).sort_values(ascending=False)
    
    # 8. Cantidad de cursos por área (solo contar los que realmente hicieron cursos)
    cursos_por_area = df[df['Realizo Cursos'] == True].groupby('Area').size()
    # Llenar con 0 las áreas que no tienen cursos
    todas_areas = df['Area'].unique()
    for area in todas_areas:
        if area not in cursos_por_area.index:
            cursos_por_area[area] = 0
    resultados['cantidad_cursos_por_area'] = cursos_por_area.sort_values(ascending=False)
    
    return resultados

# Visualizaciones
def crear_visualizaciones(df, resultados):
    fig, axes = plt.subplots(2, 3, figsize=(18, 12))
    fig.suptitle('Análisis de Desvinculaciones - Empresa Retail', fontsize=16, fontweight='bold')
    
    # 1. Desvinculaciones por área
    resultados['por_area'].plot(kind='bar', ax=axes[0, 0], color='skyblue')
    axes[0, 0].set_title('Desvinculaciones por Área')
    axes[0, 0].tick_params(axis='x', rotation=45)
    
    # 2. Desvinculaciones por año
    resultados['por_año'].plot(kind='line', ax=axes[0, 1], marker='o', color='orange')
    axes[0, 1].set_title('Tendencia de Desvinculaciones por Año')
    axes[0, 1].set_xlabel('Año')
    
    # 3. Duración promedio por área
    resultados['duracion_por_area'].plot(kind='bar', ax=axes[0, 2], color='lightgreen')
    axes[0, 2].set_title('Duración Promedio por Área (meses)')
    axes[0, 2].tick_params(axis='x', rotation=45)
    
    # 4. Tasa de finalización de cursos por área
    resultados['cursos_por_area'].plot(kind='bar', ax=axes[1, 0], color='lightcoral')
    axes[1, 0].set_title('Proporción de Cursos Completados por Área')
    axes[1, 0].tick_params(axis='x', rotation=45)
    
    # 5. Desvinculaciones por grupo de reclutamiento
    resultados['por_grupo'].plot(kind='pie', ax=axes[1, 1], autopct='%1.1f%%')
    axes[1, 1].set_title('Desvinculaciones por Grupo de Reclutamiento')
    
    # 6. Brecha salarial por área
    resultados['brecha_por_area'].plot(kind='bar', ax=axes[1, 2], color='violet')
    axes[1, 2].set_title('Brecha Salarial Promedio por Área')
    axes[1, 2].tick_params(axis='x', rotation=45)
    axes[1, 2].axhline(0, color='black', linestyle='--', linewidth=0.8)
    
    plt.tight_layout()
    plt.savefig('analisis_desvinculaciones.png', dpi=300, bbox_inches='tight')
    plt.show()
    
    # Gráfico adicional: Relación entre duración y tiempo de reclutamiento
    plt.figure(figsize=(10, 6))
    sns.scatterplot(data=df, x='Tiempo recruitment', y='Duración (meses)', hue='Area', size='Nivel', sizes=(40, 200))
    plt.title('Relación entre Tiempo de Reclutamiento y Duración en el Puesto')
    plt.savefig('relacion_tiempos.png', dpi=300, bbox_inches='tight')
    plt.show()

# Función para gráficos adicionales específicos
def crear_graficos_adicionales(df, resultados):
    # Crear figura con 2 subplots para los nuevos gráficos
    fig, axes = plt.subplots(1, 2, figsize=(18, 7))
    fig.suptitle('Análisis Adicional: Managers y Cursos por Área', fontsize=14, fontweight='bold')
    
    # 1. Porcentaje de desvinculaciones por manager (mejorado)
    manager_data = resultados['por_manager_porcentaje']
    bars = axes[0].bar(range(len(manager_data)), manager_data.values, color='gold', alpha=0.7)
    axes[0].set_title('Porcentaje de Desvinculaciones por Manager', fontweight='bold')
    axes[0].set_ylabel('Porcentaje (%)')
    axes[0].set_xlabel('Manager')
    
    # Agregar etiquetas con porcentajes en las barras
    for i, (bar, value) in enumerate(zip(bars, manager_data.values)):
        axes[0].text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.5, 
                     f'{value:.1f}%', ha='center', va='bottom', fontweight='bold')
    
    # Configurar etiquetas del eje X
    axes[0].set_xticks(range(len(manager_data)))
    axes[0].set_xticklabels(manager_data.index, rotation=45, ha='right')
    axes[0].grid(axis='y', alpha=0.3)
    
    # 2. Cantidad de cursos por área (números enteros)
    cursos_data = resultados['cantidad_cursos_por_area']
    bars2 = axes[1].bar(range(len(cursos_data)), cursos_data.values, color='lightblue', alpha=0.7)
    axes[1].set_title('Cantidad de Cursos Completados por Área', fontweight='bold')
    axes[1].set_ylabel('Cantidad de Cursos')
    axes[1].set_xlabel('Área')
    
    # Agregar etiquetas con números en las barras
    for i, (bar, value) in enumerate(zip(bars2, cursos_data.values)):
        axes[1].text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.1, 
                     f'{int(value)}', ha='center', va='bottom', fontweight='bold')
    
    # Configurar etiquetas del eje X
    axes[1].set_xticks(range(len(cursos_data)))
    axes[1].set_xticklabels(cursos_data.index, rotation=45, ha='right')
    axes[1].grid(axis='y', alpha=0.3)
    
    plt.tight_layout()
    plt.savefig('graficos_manager_cursos.png', dpi=300, bbox_inches='tight')
    plt.show()

# Función principal
def main():
    # Cargar datos
    df_desvinculaciones, df_rangos, df_managers = cargar_datos('Utimas Desvinculaciones.xlsx')
    
    # Limpiar y transformar
    df_limpio = limpiar_datos(df_desvinculaciones, df_rangos, df_managers)
    
    # Analizar
    resultados = analizar_datos(df_limpio)
    
    # Mostrar resultados clave
    print("=== PRINCIPALES HALLAZGOS ===")
    print(f"Total de desvinculaciones analizadas: {len(df_limpio)}")
    print(f"Área con más desvinculaciones: {resultados['por_area'].index[0]} ({resultados['por_area'].iloc[0]})")
    print(f"Año con más desvinculaciones: {resultados['por_año'].index[0]} ({resultados['por_año'].iloc[0]})")
    print(f"Área con mayor permanencia: {resultados['duracion_por_area'].index[0]} ({resultados['duracion_por_area'].iloc[0]:.1f} meses)")
    print(f"Área con mayor brecha salarial: {resultados['brecha_por_area'].index[0]} ({resultados['brecha_por_area'].iloc[0]:.1f})")
    print(f"Manager con más desvinculaciones: {resultados['por_manager_porcentaje'].index[0]} ({resultados['por_manager_porcentaje'].iloc[0]:.1f}%)")
    print(f"Área con más cursos completados: {resultados['cantidad_cursos_por_area'].index[0]} ({int(resultados['cantidad_cursos_por_area'].iloc[0])} cursos)")
    
    # Crear visualizaciones
    crear_visualizaciones(df_limpio, resultados)
    
    # Crear gráficos adicionales específicos
    crear_graficos_adicionales(df_limpio, resultados)
    
    # Recomendaciones basadas en el análisis
    print("\n=== RECOMENDACIONES ===")
    print("1. Investigar las causas de desvinculación en IT y Marketing (áreas con más bajas)")
    print("2. Revisar procesos de reclutamiento del Grupo C (mayor tasa de desvinculación)")
    print("3. Implementar programas de retención para empleados con brecha salarial positiva")
    print("4. Fomentar la finalización de cursos, especialmente en áreas con baja tasa de capacitación")
    print("5. Analizar la relación entre tiempo de reclutamiento y duración en el puesto")
    print("6. Revisar el liderazgo del manager con mayor porcentaje de desvinculaciones")
    print("7. Implementar programas de capacitación en áreas con menor cantidad de cursos completados")
    
    return df_limpio, resultados

if __name__ == "__main__":
    df_final, resultados_final = main()