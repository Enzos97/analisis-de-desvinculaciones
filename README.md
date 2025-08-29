# Análisis de Desvinculaciones - Empresa Retail

## 📊 Descripción del Proyecto

Este proyecto realiza un análisis completo de desvinculaciones de empleados en una empresa retail, identificando drivers estructurales y proporcionando insights para mejorar la retención de talento.

## 🎯 Objetivos

- Analizar patrones de desvinculación por área, manager y nivel
- Identificar correlaciones entre brecha salarial y duración en el puesto
- Evaluar el impacto de la capacitación en la retención de empleados
- Generar recomendaciones estratégicas para reducir la rotación

## 📁 Estructura del Proyecto

```
ejercicio1/
├── analisis_desvinculaciones.py    # Análisis básico
├── mejora_analisis.py              # Análisis avanzado con drivers estructurales
├── requirements.txt                # Dependencias
├── Utimas Desvinculaciones.xlsx    # Datos de entrada
├── README.md                       # Este archivo
└── .gitignore                      # Archivos a excluir
```

## 🚀 Instalación y Uso

### Prerrequisitos
- Python 3.7+
- pandas
- numpy
- matplotlib
- seaborn

### Instalación
```bash
pip install -r requirements.txt
```

### Ejecución
```bash
# Análisis básico
python analisis_desvinculaciones.py

# Análisis avanzado con drivers estructurales
python mejora_analisis.py
```

## 📈 Gráficos Generados

### Análisis Básico
- `analisis_desvinculaciones.png` - Gráficos principales (6 subplots)
- `relacion_tiempos.png` - Scatter plot de duración vs tiempo de reclutamiento
- `graficos_manager_cursos.png` - Managers y cursos por área

### Análisis Avanzado
- `analisis_drivers_estructurales.png` - Drivers estructurales de desvinculación
- `heatmap_correlaciones.png` - Matriz de correlaciones entre variables

## 🔍 Principales Hallazgos

### Brecha Salarial
- **Auditoria**: Mayor brecha salarial (0.50) - Alto riesgo
- **IT**: Brecha salarial negativa (-0.12) - Salarios competitivos
- **Marketing**: Brecha salarial negativa (-0.25) - Salarios por encima del mercado

### Correlaciones Críticas
- **Auditoria**: Correlación perfecta entre brecha salarial y duración (1.00)
- **IT**: Correlación negativa entre cursos y duración (-0.25)
- **Ventas**: Correlación positiva entre cursos y duración (0.45)

## 💡 Recomendaciones

1. **PRIORITARIO**: Revisar políticas salariales en Auditoria
2. **INVESTIGAR**: Factores de retención en IT (a pesar de buenos salarios)
3. **FORTALECER**: Programas de capacitación en Ventas y Compras
4. **ENFOCAR**: Desarrollo profesional en áreas con alta rotación

## 👨‍💻 Autor

Análisis desarrollado para el estudio de drivers estructurales de desvinculación en empresa retail.

## 📄 Licencia

Este proyecto es para fines educativos y de análisis empresarial.
