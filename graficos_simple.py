import pandas as pd
import matplotlib
matplotlib.use('Agg')  # Backend no interactivo
import matplotlib.pyplot as plt
import seaborn as sns
import warnings
warnings.filterwarnings('ignore')

# Configuración para mostrar gráficos en español
plt.rcParams['font.size'] = 12
sns.set_palette("husl")

def cargar_datos():
    """Cargar datos desde el archivo Excel"""
    try:
        df_desvinculaciones = pd.read_excel('Utimas Desvinculaciones.xlsx', sheet_name='Row data')
        df_rangos = pd.read_excel('Utimas Desvinculaciones.xlsx', sheet_name='Rangos')
        df_managers = pd.read_excel('Utimas Desvinculaciones.xlsx', sheet_name='Managers')
        print("✅ Datos cargados correctamente")
        return df_desvinculaciones, df_rangos, df_managers
    except Exception as e:
        print(f"❌ Error al cargar datos: {e}")
        return None, None, None

def limpiar_datos(df_desvinculaciones, df_rangos, df_managers):
    """Limpiar y transformar los datos"""
    if df_desvinculaciones is None:
        return None
        
    df = df_desvinculaciones.copy()
    
    # Convertir fechas
    df['Fecha comienzo'] = pd.to_datetime(df['Fecha comienzo'])
    df['Fecha fin'] = pd.to_datetime(df['Fecha fin'])
    
    # Calcular duración en meses
    df['Duración (meses)'] = ((df['Fecha fin'] - df['Fecha comienzo']).dt.days / 30).round(1)
    
    # Año de desvinculación
    df['Año desvinculación'] = df['Fecha fin'].dt.year
    
    # Convertir SI/NO a booleano
    df['Realizo Cursos'] = df['Realizo Cursos'].map({'SI': True, 'NO': False})
    
    # Unir con managers
    df_managers['Nombre Manager'] = df_managers['Nombre'] + ' ' + df_managers['Apellido']
    df = df.merge(df_managers[['Id', 'Nombre Manager']], 
                 left_on='Manager', right_on='Id', how='left')
    
    # Brecha salarial
    rango_orden = {f'Rango {i}': i for i in range(1, 11)}
    df['Valor RS'] = df['Rango Salarial'].map(rango_orden)
    df['Valor RS competencia'] = df['RS competencia'].map(rango_orden)
    df['Brecha salarial'] = df['Valor RS competencia'] - df['Valor RS']
    
    print("✅ Datos limpiados y transformados")
    return df

def analizar_datos(df):
    """Realizar análisis de los datos"""
    resultados = {}
    
    resultados['por_area'] = df['Area'].value_counts()
    resultados['por_año'] = df['Año desvinculación'].value_counts().sort_index()
    resultados['duracion_por_area'] = df.groupby('Area')['Duración (meses)'].mean().sort_values(ascending=False)
    resultados['cursos_por_area'] = df.groupby('Area')['Realizo Cursos'].mean().sort_values(ascending=False)
    resultados['por_grupo'] = df['Grupo recruitment'].value_counts()
    resultados['brecha_por_area'] = df.groupby('Area')['Brecha salarial'].mean().sort_values(ascending=False)
    
    return resultados

def crear_visualizaciones(df, resultados, df_rangos):
    """Crear gráficos del análisis incluyendo rangos salariales"""
    print("🎨 Creando dashboard principal...")
    
    # Dashboard principal
    fig, axes = plt.subplots(2, 4, figsize=(24, 12))
    fig.suptitle('Análisis de Desvinculaciones - Empresa Retail', fontsize=16, fontweight='bold')
    
    # Gráfico 1: Desvinculaciones por área
    resultados['por_area'].plot(kind='bar', ax=axes[0, 0], color='skyblue')
    axes[0, 0].set_title('Desvinculaciones por Área')
    axes[0, 0].tick_params(axis='x', rotation=45)
    
    # Gráfico 2: Tendencia por año
    resultados['por_año'].plot(kind='line', ax=axes[0, 1], marker='o', color='orange')
    axes[0, 1].set_title('Tendencia de Desvinculaciones por Año')
    
    # Gráfico 3: Duración por área
    resultados['duracion_por_area'].plot(kind='bar', ax=axes[0, 2], color='lightgreen')
    axes[0, 2].set_title('Duración Promedio por Área (meses)')
    axes[0, 2].tick_params(axis='x', rotation=45)
    
    # Gráfico 4: Cursos por área
    resultados['cursos_por_area'].plot(kind='bar', ax=axes[0, 3], color='lightcoral')
    axes[0, 3].set_title('Proporción de Cursos Completados por Área')
    axes[0, 3].tick_params(axis='x', rotation=45)
    
    # Gráfico 5: Por grupo de reclutamiento
    resultados['por_grupo'].plot(kind='pie', ax=axes[1, 0], autopct='%1.1f%%')
    axes[1, 0].set_title('Desvinculaciones por Grupo de Reclutamiento')
    
    # Gráfico 6: Brecha salarial
    resultados['brecha_por_area'].plot(kind='bar', ax=axes[1, 1], color='violet')
    axes[1, 1].set_title('Brecha Salarial Promedio por Área')
    axes[1, 1].tick_params(axis='x', rotation=45)
    axes[1, 1].axhline(0, color='black', linestyle='--', linewidth=0.8)
    
    # Gráfico 7: Distribución de Rangos Salariales
    if df_rangos is not None:
        print("📊 Agregando gráfico de rangos salariales...")
        rangos = df_rangos['Rango'].values
        desde = df_rangos['desde'].values
        hasta = df_rangos['hasta'].values
        
        x_pos = range(len(rangos))
        axes[1, 2].bar(x_pos, desde, alpha=0.7, label='Salario Mínimo', color='lightblue')
        axes[1, 2].bar(x_pos, [h-d for h, d in zip(hasta, desde)], bottom=desde, 
                       alpha=0.7, label='Diferencia', color='darkblue')
        axes[1, 2].set_title('Rangos Salariales por Nivel')
        axes[1, 2].set_xlabel('Rango')
        axes[1, 2].set_ylabel('Salario ($)')
        axes[1, 2].set_xticks(x_pos)
        axes[1, 2].set_xticklabels(rangos, rotation=45)
        axes[1, 2].legend()
        
        # Agregar valores en las barras
        for i, (d, h) in enumerate(zip(desde, hasta)):
            axes[1, 2].text(i, h + (h-d)*0.1, f'${h:,.0f}', 
                           ha='center', va='bottom', fontsize=9)
    
    # Gráfico 8: Distribución de Empleados por Rango Salarial
    if df_rangos is not None:
        print("📊 Agregando gráfico de distribución por rango...")
        empleados_por_rango = df['Rango Salarial'].value_counts().sort_index()
        rangos_disponibles = [f'Rango {i}' for i in range(1, 11)]
        
        empleados_completo = pd.Series(0, index=rangos_disponibles)
        empleados_completo.update(empleados_por_rango)
        
        empleados_completo.plot(kind='bar', ax=axes[1, 3], color='gold', alpha=0.8)
        axes[1, 3].set_title('Distribución de Empleados por Rango Salarial')
        axes[1, 3].set_xlabel('Rango Salarial')
        axes[1, 3].set_ylabel('Cantidad de Empleados')
        axes[1, 3].tick_params(axis='x', rotation=45)
        
        # Agregar valores en las barras
        for i, v in enumerate(empleados_completo):
            if v > 0:
                axes[1, 3].text(i, v + 0.1, str(int(v)), 
                               ha='center', va='bottom', fontsize=9)
    
    print("💾 Guardando dashboard principal...")
    plt.tight_layout()
    plt.savefig('analisis_desvinculaciones.png', dpi=300, bbox_inches='tight')
    plt.close()  # Cerrar figura para liberar memoria
    print("✅ Dashboard principal guardado como 'analisis_desvinculaciones.png'")
    
    # Gráfico adicional
    print("🎨 Creando gráfico de correlación...")
    plt.figure(figsize=(10, 6))
    scatter = sns.scatterplot(data=df, x='Tiempo recruitment', y='Duración (meses)', 
                             hue='Area', size='Nivel', sizes=(40, 200))
    plt.title('Relación entre Tiempo de Reclutamiento y Duración en el Puesto')
    plt.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
    plt.savefig('relacion_tiempos.png', dpi=300, bbox_inches='tight')
    plt.close()  # Cerrar figura para liberar memoria
    print("✅ Gráfico de correlación guardado como 'relacion_tiempos.png'")
    
    print("\n🎉 ¡Todos los gráficos generados exitosamente!")
    print("📁 Archivos guardados:")
    print("   - analisis_desvinculaciones.png")
    print("   - relacion_tiempos.png")

def main():
    """Función principal para generar solo gráficos"""
    print("🚀 Iniciando generación de gráficos...")
    
    # Cargar datos
    df_desvinculaciones, df_rangos, df_managers = cargar_datos()
    if df_desvinculaciones is None:
        return
    
    # Limpiar datos
    df_limpio = limpiar_datos(df_desvinculaciones, df_rangos, df_managers)
    if df_limpio is None:
        return
    
    # Analizar
    resultados = analizar_datos(df_limpio)
    
    # Crear visualizaciones
    crear_visualizaciones(df_limpio, resultados, df_rangos)

if __name__ == "__main__":
    main()

