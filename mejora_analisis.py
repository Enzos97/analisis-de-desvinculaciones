# Nuevas funciones para mejorar el análisis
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

# Análisis exploratorio básico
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

# Visualizaciones básicas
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

def mejorar_analisis_datos(df):
    """
    Mejora el análisis de datos para identificar drivers estructurales
    """
    resultados = {}
    
    # Análisis de relación entre brecha salarial y duración en el puesto
    # Calcular correlación por área de manera más robusta
    brecha_vs_duracion = {}
    for area in df['Area'].unique():
        df_area = df[df['Area'] == area]
        if len(df_area) > 1:  # Necesitamos al menos 2 puntos para correlación
            corr = df_area['Brecha salarial'].corr(df_area['Duración (meses)'])
            brecha_vs_duracion[area] = corr if not pd.isna(corr) else 0
        else:
            brecha_vs_duracion[area] = 0
    
    resultados['brecha_vs_duracion'] = pd.Series(brecha_vs_duracion).sort_values(ascending=False)
    
    # Análisis de relación entre realización de cursos y duración
    cursos_vs_duracion = {}
    for area in df['Area'].unique():
        df_area = df[df['Area'] == area]
        if len(df_area) > 1:
            corr = df_area['Realizo Cursos'].corr(df_area['Duración (meses)'])
            cursos_vs_duracion[area] = corr if not pd.isna(corr) else 0
        else:
            cursos_vs_duracion[area] = 0
    
    resultados['cursos_vs_duracion'] = pd.Series(cursos_vs_duracion).sort_values(ascending=False)
    
    # Agrupar brecha salarial por niveles
    resultados['brecha_por_nivel'] = df.groupby('Nivel')['Brecha salarial'].mean().sort_values(ascending=False)
    
    # Duración promedio por nivel
    resultados['duracion_por_nivel'] = df.groupby('Nivel')['Duración (meses)'].mean().sort_values(ascending=False)
    
    return resultados

def crear_visualizaciones_mejoradas(df, resultados, resultados_mejorados):
    """
    Crear visualizaciones mejoradas para drivers estructurales
    """
    # Configuración de estilo
    plt.style.use('default')
    sns.set_palette("husl")
    
    # 1. GRÁFICO MEJORADO: Brecha salarial por área (horizontal y más claro)
    fig, axes = plt.subplots(2, 2, figsize=(16, 12))
    fig.suptitle('Análisis de Drivers Estructurales de Desvinculación', fontsize=16, fontweight='bold')
    
    # Gráfico 1: Brecha salarial por área (mejorado)
    brecha_data = resultados['brecha_por_area'].sort_values()
    colors = ['red' if x > 0 else 'green' for x in brecha_data.values]
    bars = axes[0, 0].barh(range(len(brecha_data)), brecha_data.values, color=colors, alpha=0.7)
    axes[0, 0].set_title('Brecha Salarial por Área (Positiva = Desfavorable)', fontweight='bold')
    axes[0, 0].set_yticks(range(len(brecha_data)))
    axes[0, 0].set_yticklabels(brecha_data.index)
    axes[0, 0].axvline(0, color='black', linestyle='-', linewidth=1)
    
    # Añadir etiquetas de valor
    for i, (bar, value) in enumerate(zip(bars, brecha_data.values)):
        axes[0, 0].text(bar.get_width() + (0.05 if value >= 0 else -0.3), 
                       bar.get_y() + bar.get_height()/2, 
                       f'{value:.2f}', ha='left' if value >= 0 else 'right', 
                       va='center', fontweight='bold')
    
    # Gráfico 2: Relación entre brecha salarial y duración por área
    areas = resultados_mejorados['brecha_vs_duracion'].index
    correlaciones = resultados_mejorados['brecha_vs_duracion'].values
    
    # Crear matriz de colores según el valor de correlación
    color_map = []
    for corr in correlaciones:
        if corr < -0.3:
            color_map.append('green')  # Correlación negativa fuerte (bueno)
        elif corr > 0.3:
            color_map.append('red')    # Correlación positiva fuerte (malo)
        else:
            color_map.append('gray')   # Correlación débil
    
    bars = axes[0, 1].bar(range(len(correlaciones)), correlaciones, color=color_map, alpha=0.7)
    axes[0, 1].set_title('Correlación: Brecha Salarial vs Duración por Área', fontweight='bold')
    axes[0, 1].set_ylabel('Coeficiente de Correlación')
    axes[0, 1].set_xticks(range(len(areas)))
    axes[0, 1].set_xticklabels(areas, rotation=45, ha='right')
    axes[0, 1].axhline(0, color='black', linestyle='-', linewidth=1)
    
    # Añadir etiquetas de valor
    for i, (bar, value) in enumerate(zip(bars, correlaciones)):
        axes[0, 1].text(bar.get_x() + bar.get_width()/2, 
                       bar.get_height() + (0.01 if value >= 0 else -0.03), 
                       f'{value:.2f}', ha='center', 
                       va='bottom' if value >= 0 else 'top', fontweight='bold')
    
    # Gráfico 3: Brecha salarial por nivel
    nivel_data = resultados_mejorados['brecha_por_nivel']
    colors = ['red' if x > 0 else 'green' for x in nivel_data.values]
    bars = axes[1, 0].bar(range(len(nivel_data)), nivel_data.values, color=colors, alpha=0.7)
    axes[1, 0].set_title('Brecha Salarial por Nivel', fontweight='bold')
    axes[1, 0].set_ylabel('Brecha Salarial')
    axes[1, 0].set_xlabel('Nivel')
    axes[1, 0].set_xticks(range(len(nivel_data)))
    axes[1, 0].set_xticklabels(nivel_data.index)
    axes[1, 0].axhline(0, color='black', linestyle='-', linewidth=1)
    
    # Añadir etiquetas de valor
    for i, (bar, value) in enumerate(zip(bars, nivel_data.values)):
        axes[1, 0].text(bar.get_x() + bar.get_width()/2, 
                       bar.get_height() + (0.05 if value >= 0 else -0.1), 
                       f'{value:.2f}', ha='center', 
                       va='bottom' if value >= 0 else 'top', fontweight='bold')
    
    # Gráfico 4: Relación entre cursos y duración
    cursos_corr = resultados_mejorados['cursos_vs_duracion']
    colors = ['green' if x > 0 else 'red' for x in cursos_corr.values]
    bars = axes[1, 1].bar(range(len(cursos_corr)), cursos_corr.values, color=colors, alpha=0.7)
    axes[1, 1].set_title('Correlación: Cursos Completados vs Duración', fontweight='bold')
    axes[1, 1].set_ylabel('Coeficiente de Correlación')
    axes[1, 1].set_xticks(range(len(cursos_corr)))
    axes[1, 1].set_xticklabels(cursos_corr.index, rotation=45, ha='right')
    axes[1, 1].axhline(0, color='black', linestyle='-', linewidth=1)
    
    # Añadir etiquetas de valor
    for i, (bar, value) in enumerate(zip(bars, cursos_corr.values)):
        axes[1, 1].text(bar.get_x() + bar.get_width()/2, 
                       bar.get_height() + (0.01 if value >= 0 else -0.03), 
                       f'{value:.2f}', ha='center', 
                       va='bottom' if value >= 0 else 'top', fontweight='bold')
    
    plt.tight_layout()
    plt.savefig('analisis_drivers_estructurales.png', dpi=300, bbox_inches='tight')
    plt.show()
    
    # 2. Heatmap de correlaciones para identificar drivers
    plt.figure(figsize=(10, 8))
    
    # Seleccionar variables numéricas para el heatmap
    numeric_vars = df.select_dtypes(include=[np.number]).columns
    numeric_df = df[numeric_vars]
    
    # Calcular matriz de correlación
    corr_matrix = numeric_df.corr()
    
    # Crear máscara para la mitad superior
    mask = np.triu(np.ones_like(corr_matrix, dtype=bool))
    
    # Heatmap
    sns.heatmap(corr_matrix, mask=mask, annot=True, cmap='RdBu_r', center=0,
                square=True, linewidths=.5, cbar_kws={"shrink": .5})
    plt.title('Matriz de Correlación: Variables de Desvinculación', fontweight='bold')
    plt.tight_layout()
    plt.savefig('heatmap_correlaciones.png', dpi=300, bbox_inches='tight')
    plt.show()

# Actualizar la función main para incluir el nuevo análisis
def main_mejorada():
    # Cargar datos
    df_desvinculaciones, df_rangos, df_managers = cargar_datos('Utimas Desvinculaciones.xlsx')
    
    # Limpiar y transformar
    df_limpio = limpiar_datos(df_desvinculaciones, df_rangos, df_managers)
    
    # Analizar (análisis original)
    resultados = analizar_datos(df_limpio)
    
    # Nuevo análisis para drivers estructurales
    resultados_mejorados = mejorar_analisis_datos(df_limpio)
    
    # Mostrar resultados clave
    print("=== PRINCIPALES HALLAZGOS - DRIVERS ESTRUCTURALES ===")
    print(f"Total de desvinculaciones analizadas: {len(df_limpio)}")
    
    # Hallazgos sobre brecha salarial
    area_mayor_brecha = resultados['brecha_por_area'].index[0]
    valor_mayor_brecha = resultados['brecha_por_area'].iloc[0]
    print(f"Área con mayor brecha salarial: {area_mayor_brecha} ({valor_mayor_brecha:.2f})")
    
    # Hallazgos sobre correlaciones
    max_corr_brecha = resultados_mejorados['brecha_vs_duracion'].max()
    min_corr_brecha = resultados_mejorados['brecha_vs_duracion'].min()
    area_max_corr = resultados_mejorados['brecha_vs_duracion'].idxmax()
    area_min_corr = resultados_mejorados['brecha_vs_duracion'].idxmin()
    
    print(f"Mayor correlación brecha-duración: {area_max_corr} ({max_corr_brecha:.2f})")
    print(f"Menor correlación brecha-duración: {area_min_corr} ({min_corr_brecha:.2f})")
    
    # Hallazgos por nivel
    nivel_mayor_brecha = resultados_mejorados['brecha_por_nivel'].index[0]
    valor_nivel_brecha = resultados_mejorados['brecha_por_nivel'].iloc[0]
    print(f"Nivel con mayor brecha salarial: {nivel_mayor_brecha} ({valor_nivel_brecha:.2f})")
    
    # Crear visualizaciones originales
    crear_visualizaciones(df_limpio, resultados)
    
    # Crear visualizaciones adicionales
    crear_graficos_adicionales(df_limpio, resultados)
    
    # Crear NUEVAS visualizaciones para drivers estructurales
    crear_visualizaciones_mejoradas(df_limpio, resultados, resultados_mejorados)
    
    # Recomendaciones mejoradas basadas en el análisis
    print("\n=== RECOMENDACIONES MEJORADAS ===")
    print("1. PRIORITARIO: Revisar políticas salariales en áreas con brecha positiva:")
    for area, brecha in resultados['brecha_por_area'].items():
        if brecha > 0.5:  # Umbral para considerar brecha significativa
            print(f"   - {area}: brecha de {brecha:.2f}")
    
    print("\n2. INVESTIGAR: Áreas con alta correlación negativa entre brecha y duración:")
    for area, corr in resultados_mejorados['brecha_vs_duracion'].items():
        if corr < -0.4:  # Correlación negativa fuerte
            print(f"   - {area}: correlación de {corr:.2f} (la brecha afecta fuertemente la duración)")
    
    print("\n3. FORTALECER: Programas de capacitación en áreas con correlación positiva cursos-duración:")
    for area, corr in resultados_mejorados['cursos_vs_duracion'].items():
        if corr > 0.3:  # Correlación positiva
            print(f"   - {area}: correlación de {corr:.2f} (los cursos aumentan la retención)")
    
    print("\n4. ENFOCAR: Niveles con mayor brecha salarial:")
    for nivel, brecha in resultados_mejorados['brecha_por_nivel'].items():
        if brecha > 0.5:  # Umbral para considerar brecha significativa
            print(f"   - Nivel {nivel}: brecha de {brecha:.2f}")
    
    return df_limpio, resultados, resultados_mejorados

# Ejecutar la versión mejorada
if __name__ == "__main__":
    df_final, resultados_final, resultados_mejorados = main_mejorada()