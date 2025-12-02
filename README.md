# ✈️ Passenger Traffic Analysis Dashboard

Un dashboard interactivo construido con **Streamlit** para analizar el tráfico de pasajeros aéreos a nivel global y por país.

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![Streamlit](https://img.shields.io/badge/Streamlit-1.31+-red.svg)
![License](https://img.shields.io/badge/License-MIT-green.svg)

---

## 📋 Descripción

Este proyecto proporciona una herramienta visual e interactiva para explorar y analizar datos históricos de tráfico de pasajeros aéreos. Permite comparar estadísticas entre países, identificar tendencias estacionales, y generar pronósticos utilizando modelos de series temporales avanzados.

---

## 🚀 Features

### 📊 Modos de Análisis
- **Vista Global**: Análisis agregado de todos los países o filtrado por región turística
- **Vista por País**: Análisis detallado de uno o más países seleccionados

### 📈 Tipos de Tráfico
- **Total**: Número total de pasajeros aéreos (miles)
- **Doméstico**: Pasajeros en vuelos nacionales
- **Internacional**: Pasajeros en vuelos internacionales
- **Total (Otras Fuentes)**: Datos de fuentes alternativas

### 🗺️ Regiones Turísticas
Filtrado por 12 regiones geográficas:
- América del Norte
- América Central y Caribe
- América del Sur
- Europa Occidental
- Europa Oriental
- Medio Oriente
- Norte de África
- África Subsahariana
- Asia del Sur
- Sudeste Asiático
- Asia Oriental
- Oceanía

### 📉 Visualizaciones Interactivas
- **Gráfico de Series Temporales**: Evolución del tráfico de pasajeros con líneas y marcadores
- **Mapa de Calor Mensual**: Patrones estacionales por mes y año
- **Gráfico de Barras Comparativo**: Ranking de países por volumen de pasajeros
- **Tabla de Datos**: Vista detallada de los datos crudos con formato

### 🔮 Análisis Avanzado de Series Temporales
- **Descomposición de Series Temporales**: 
  - Componente de tendencia
  - Componente estacional
  - Residuos
- **Pronóstico con Prophet**:
  - Predicción a 12 meses
  - Intervalos de confianza
  - Visualización de datos históricos vs pronóstico

### ⚙️ Controles Interactivos
- **Selector de Rango de Fechas**: Filtrado temporal mediante slider
- **Selector de Año**: Comparación por año específico o todos los años
- **Intercambio de Ejes**: Opción global y por gráfico para rotar ejes X/Y
- **Multi-selección de Países**: Comparación simultánea de múltiples países

### 📱 KPIs Dinámicos
**Vista Global:**
- Promedio diario de pasajeros
- Tasa de crecimiento mes a mes
- Número de países con datos
- Tráfico promedio por país

**Vista por País:**
- Total de pasajeros
- Pasajeros domésticos
- Pasajeros internacionales
- Total de otras fuentes

### 🎨 Diseño
- Tema oscuro optimizado para visualización de datos
- Paleta de colores consistente y accesible
- Interfaz responsive
- Tooltips informativos en todos los controles

---

## 🛠️ Instalación

### Requisitos Previos
- Python 3.8 o superior
- pip (gestor de paquetes de Python)

### Pasos de Instalación

1. **Clonar el repositorio**
   ```bash
   git clone <url-del-repositorio>
   cd "Datarush 2025"
   ```

2. **Instalar dependencias**
   ```bash
   pip install -r requirements.txt
   ```
   
   O instalar manualmente:
   ```bash
   pip install streamlit pandas plotly numpy statsmodels prophet
   ```

---

## ▶️ Ejecución

Para iniciar el dashboard:

```bash
streamlit run passenger_dashboard.py
```

El dashboard estará disponible en:
- **Local**: http://localhost:8501
- **Red**: http://[tu-ip]:8501

Para detener el servidor, presiona `Ctrl + C` en la terminal.

---

## 📁 Estructura del Proyecto

```
Datarush 2025/
├── passenger_dashboard.py    # Aplicación principal de Streamlit
├── monthly_passengers.csv    # Datos de pasajeros mensuales por país
├── countries.csv             # Información de países (códigos ISO3, nombres)
├── global_holidays.csv       # Datos de días festivos globales
├── requirements.txt          # Dependencias del proyecto
└── README.md                 # Este archivo
```

---

## 📊 Datos

### monthly_passengers.csv
Contiene datos mensuales de tráfico de pasajeros con las siguientes columnas:
- `ISO3`: Código de país ISO 3166-1 alfa-3
- `Year`: Año
- `Month`: Mes (1-12)
- `Total`: Total de pasajeros
- `Domestic`: Pasajeros domésticos
- `International`: Pasajeros internacionales
- `Total_OS`: Total de otras fuentes

### countries.csv
Mapeo de códigos ISO3 a nombres de países.

---

## 🧰 Tecnologías Utilizadas

| Tecnología | Uso |
|------------|-----|
| **Streamlit** | Framework de dashboard web |
| **Pandas** | Manipulación y análisis de datos |
| **Plotly** | Visualizaciones interactivas |
| **NumPy** | Operaciones numéricas |
| **Statsmodels** | Descomposición de series temporales |
| **Prophet** | Pronóstico de series temporales |

---

## 📝 Uso

1. **Selecciona el modo de análisis** en la barra lateral (Global o por País)
2. **Elige el tipo de tráfico** que deseas analizar
3. **Filtra por región** (en vista global) o **selecciona países** (en vista por país)
4. **Ajusta el rango de fechas** usando el slider
5. **Activa análisis avanzados** (descomposición y pronóstico) cuando analices un solo país
6. **Explora las visualizaciones** e interactúa con los gráficos
7. **Exporta datos** desde la tabla de datos crudos

---

## 🤝 Contribuciones

Las contribuciones son bienvenidas. Por favor:

1. Haz fork del proyecto
2. Crea una rama para tu feature (`git checkout -b feature/nueva-funcionalidad`)
3. Commit tus cambios (`git commit -m 'Añadir nueva funcionalidad'`)
4. Push a la rama (`git push origin feature/nueva-funcionalidad`)
5. Abre un Pull Request

---

## 📄 Licencia

Este proyecto está bajo la Licencia MIT. Ver el archivo `LICENSE` para más detalles.

---

## 👥 Autores

- **Datarush 2025 Team**

---

<p align="center">
  Hecho con ❤️ usando Streamlit
</p>
