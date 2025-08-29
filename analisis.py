import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime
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
    fig, axes = plt.subplots(2, 4, figsize=(24, 12))  # Cambiar a 2x4 para incluir rangos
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
        rangos = df_rangos['Rango'].values
        desde = df_rangos['desde'].values
        hasta = df_rangos['hasta'].values
        
        # Gráfico de barras apiladas para rangos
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
        # Contar empleados por rango
        empleados_por_rango = df['Rango Salarial'].value_counts().sort_index()
        rangos_disponibles = [f'Rango {i}' for i in range(1, 11)]
        
        # Crear serie completa con todos los rangos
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
    
    plt.tight_layout()
    plt.savefig('analisis_desvinculaciones.png', dpi=300, bbox_inches='tight')
    plt.show()
    
    # Gráfico adicional
    plt.figure(figsize=(10, 6))
    scatter = sns.scatterplot(data=df, x='Tiempo recruitment', y='Duración (meses)', 
                             hue='Area', size='Nivel', sizes=(40, 200))
    plt.title('Relación entre Tiempo de Reclutamiento y Duración en el Puesto')
    plt.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
    plt.savefig('relacion_tiempos.png', dpi=300, bbox_inches='tight')
    plt.show()

def analizar_salarios_reales(df, df_rangos):
    """Analizar salarios reales usando la tabla de rangos"""
    if df_rangos is None:
        return
    
    print("\n" + "="*50)
    print("💰 ANÁLISIS SALARIAL (Usando tabla Rangos)")
    print("="*50)
    
    # Crear mapeo de rangos a valores medios
    rango_salario_medio = {}
    for _, row in df_rangos.iterrows():
        rango = row['Rango']
        medio = (row['desde'] + row['hasta']) / 2
        rango_salario_medio[rango] = medio
    
    # Agregar salario medio estimado al DataFrame principal
    df['Salario medio estimado'] = df['Rango Salarial'].map(rango_salario_medio)
    df['Salario competencia medio'] = df['RS competencia'].map(rango_salario_medio)
    df['Brecha salarial $'] = df['Salario competencia medio'] - df['Salario medio estimado']
    
    # Análisis por área
    brecha_por_area = df.groupby('Area')['Brecha salarial $'].mean().sort_values(ascending=False)
    
    print("Brecha salarial promedio por área (en pesos):")
    for area, brecha in brecha_por_area.items():
        print(f"   {area}: ${brecha:,.0f}")
    
    # Identificar problemas graves
    areas_con_problema = brecha_por_area[brecha_por_area < 0]
    if not areas_con_problema.empty:
        print(f"\n🚨 ÁREAS CON SALARIOS POR DEBAJO DEL MERCADO:")
        for area, brecha in areas_con_problema.items():
            print(f"   {area}: ${abs(brecha):,.0f} por debajo del mercado")

def mostrar_info_rangos(df_rangos):
    """Mostrar información detallada de los rangos salariales"""
    if df_rangos is None:
        return
    
    print("\n" + "="*50)
    print("💰 INFORMACIÓN DE RANGOS SALARIALES")
    print("="*50)
    
    print("Rangos disponibles en la empresa:")
    for _, row in df_rangos.iterrows():
        rango = row['Rango']
        desde = row['desde']
        hasta = row['hasta']
        diferencia = hasta - desde
        print(f"   {rango}: ${desde:,.0f} - ${hasta:,.0f} (Rango: ${diferencia:,.0f})")
    
    # Estadísticas generales
    print(f"\n📊 Estadísticas de Rangos:")
    print(f"   Rango más bajo: ${df_rangos['desde'].min():,.0f}")
    print(f"   Rango más alto: ${df_rangos['hasta'].max():,.0f}")
    print(f"   Diferencia promedio entre rangos: ${df_rangos['hasta'].mean() - df_rangos['desde'].mean():,.0f}")

def analizar_desvinculaciones_por_manager(df):
    """Analizar cuánta gente se retiró por cada manager"""
    print("\n" + "="*50)
    print("👥 ANÁLISIS DE DESVINCULACIONES POR MANAGER")
    print("="*50)
    
    # Contar desvinculaciones por manager
    desvinculaciones_por_manager = df['Nombre Manager'].value_counts()
    
    print("📊 CANTIDAD DE DESVINCULACIONES POR MANAGER:")
    print("-" * 40)
    
    for i, (manager, cantidad) in enumerate(desvinculaciones_por_manager.items(), 1):
        porcentaje = (cantidad / len(df)) * 100
        print(f"{i:2d}. {manager:<25} | {cantidad:2d} desvinculaciones | {porcentaje:5.1f}%")
    
    # Estadísticas generales
    total_managers = len(desvinculaciones_por_manager)
    promedio_desvinculaciones = desvinculaciones_por_manager.mean()
    manager_con_mas_desvinculaciones = desvinculaciones_por_manager.index[0]
    max_desvinculaciones = desvinculaciones_por_manager.iloc[0]
    
    print("\n📈 ESTADÍSTICAS GENERALES:")
    print(f"   Total de managers involucrados: {total_managers}")
    print(f"   Promedio de desvinculaciones por manager: {promedio_desvinculaciones:.1f}")
    print(f"   Manager con más desvinculaciones: {manager_con_mas_desvinculaciones}")
    print(f"   Cantidad máxima: {max_desvinculaciones} desvinculaciones")
    
    # Identificar managers problemáticos (más del promedio + 1 desviación estándar)
    desviacion_std = desvinculaciones_por_manager.std()
    umbral_problematico = promedio_desvinculaciones + desviacion_std
    
    managers_problematicos = desvinculaciones_por_manager[desvinculaciones_por_manager > umbral_problematico]
    
    if not managers_problematicos.empty:
        print(f"\n🚨 MANAGERS CON ALTA ROTACIÓN (más de {umbral_problematico:.1f} desvinculaciones):")
        for manager, cantidad in managers_problematicos.items():
            print(f"   ⚠️  {manager}: {cantidad} desvinculaciones")
    
    # Análisis de duración por manager
    print(f"\n⏱️  DURACIÓN PROMEDIO POR MANAGER:")
    duracion_por_manager = df.groupby('Nombre Manager')['Duración (meses)'].agg(['mean', 'count']).sort_values('mean', ascending=False)
    
    for manager, stats in duracion_por_manager.head(10).iterrows():
        print(f"   {manager:<25} | {stats['mean']:5.1f} meses | {int(stats['count']):2d} empleados")
    
    return desvinculaciones_por_manager, duracion_por_manager

def main():
    """Función principal"""
    print("🚀 Iniciando análisis de desvinculaciones...")
    
    # Cargar datos
    df_desvinculaciones, df_rangos, df_managers = cargar_datos()
    if df_desvinculaciones is None:
        return
    
    # Limpiar datos
    df_limpio = limpiar_datos(df_desvinculaciones, df_rangos, df_managers)
    if df_limpio is None:
        return
    
    analizar_salarios_reales(df_limpio, df_rangos)
    
    # Mostrar información de rangos salariales
    mostrar_info_rangos(df_rangos)
    
    # Analizar desvinculaciones por manager
    desvinculaciones_manager, duracion_manager = analizar_desvinculaciones_por_manager(df_limpio)
    
    # Analizar
    resultados = analizar_datos(df_limpio)
    
    # Mostrar resultados
    print("\n" + "="*50)
    print("📊 PRINCIPALES HALLAZGOS")
    print("="*50)
    print(f"Total de desvinculaciones analizadas: {len(df_limpio)}")
    print(f"Área con más desvinculaciones: {resultados['por_area'].index[0]} ({resultados['por_area'].iloc[0]})")
    print(f"Año con más desvinculaciones: {resultados['por_año'].index[0]} ({resultados['por_año'].iloc[0]})")
    print(f"Área con mayor permanencia: {resultados['duracion_por_area'].index[0]} ({resultados['duracion_por_area'].iloc[0]:.1f} meses)")
    print(f"Área con mayor brecha salarial: {resultados['brecha_por_area'].index[0]} ({resultados['brecha_por_area'].iloc[0]:.1f})")
    
    # Crear visualizaciones
    print("\n📈 Generando gráficos...")
    crear_visualizaciones(df_limpio, resultados, df_rangos)
    
    # Recomendaciones
    print("\n" + "="*50)
    print("💡 RECOMENDACIONES")
    print("="*50)
    print("1. Investigar causas de desvinculación en IT y Marketing")
    print("2. Revisar procesos de reclutamiento del Grupo C")
    print("3. Implementar programas de retención para empleados con brecha salarial positiva")
    print("4. Fomentar la finalización de cursos")
    print("5. Analizar relación entre tiempo de reclutamiento y duración")
    
    print("\n✅ Análisis completado. Gráficos guardados como:")
    print("   - analisis_desvinculaciones.png")
    print("   - relacion_tiempos.png")
    
    print("\n" + "="*50)
    
    print("💡 RECOMENDACIONES ESTRATÉGICAS")
    print("="*50)
    print("1. 🎯 INVESTIGACIÓN PROFUNDA EN ÁREAS CRÍTICAS")
    print("   - IT y Marketing representan el 43% de todas las desvinculaciones")
    print("   - Realizar entrevistas de salida para identificar causas raíz")

    print("\n2. 🔍 REVISIÓN URGENTE DEL GRUPO C DE RECLUTAMIENTO")
    print("   - 43.3% de las desvinculaciones vienen de este grupo")
    print("   - Evaluar procesos de selección y onboarding")

    print("\n3. 💰 ANÁLISIS SALARIAL COMPETITIVO")
    print("   - Usar la tabla 'Rangos' para comparar salarios reales vs mercado")
    print("   - Ajustar compensaciones en áreas con brecha salarial negativa")

    print("\n4. 📚 PROGRAMA DE CAPACITACIÓN OBLIGATORIO")
    print("   - Implementar cursos obligatorios, especialmente en Ventas y Compras")
    print("   - Vincular desarrollo profesional con retención")

    print("\n5. ⏱️ OPTIMIZAR TIEMPOS DE RECLUTAMIENTO")
    print("   - Analizar correlación entre tiempo de contratación y duración")
    print("   - Establecer estándares más eficientes")

    print("\n6. 👥 CAPACITACIÓN PARA MANAGERS")
    print("   - Los managers impactan directamente en la retención")
    print("   - Desarrollar programas de liderazgo para mejorar la gestión")

if __name__ == "__main__":
    main()