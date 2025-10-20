# Sistema de Reconocimiento Facial con Análisis de Emociones

Este proyecto es una aplicación de escritorio desarrollada en Python que realiza identificación facial y clasificación de emociones en tiempo real utilizando una cámara web.

## 🚀 Características Principales

### ✨ Funcionalidades Core
* **Registro de Personas:** Captura de rostros y almacenamiento de perfiles con cédula de identidad
* **Reconocimiento en Tiempo Real:** Identifica personas registradas y detecta desconocidos
* **Análisis de 7 Emociones:** Clasifica las emociones faciales en español (Felicidad, Tristeza, Enojado, Sorpresa, Neutral, Miedo, Disgusto)
* **Base de Datos Robusta:** Almacena perfiles y un historial completo de todas las detecciones
* **Gestión Completa:** Modificar y eliminar personas registradas con sus datos

### 📊 Sistema de Reportes Avanzado
* **Gráficos por Persona:** Visualización con colores únicos asignados a cada persona
* **Gráficos Individuales:** Análisis detallado de emociones por persona con colores por emoción
* **Múltiples Tipos de Gráficos:** Barras, circulares y líneas
* **Leyenda Visual:** Muestra nombres y colores asignados a cada persona
* **Exportación de Datos:** Permite exportar el historial de detecciones a formato CSV

### 🛠️ Gestión de Datos
* **Limpieza Completa:** Opción para eliminar todos los datos del sistema
* **Modificación de Perfiles:** Editar nombre, apellido y cédula de personas registradas
* **Eliminación Selectiva:** Borrar personas específicas y sus registros asociados
* **Validación de Datos:** Prevención de cédulas duplicadas y validación de formato

## 🛠️ Pila Tecnológica

* **Lenguaje:** Python 3.9+
* **Librerías Principales:**
    * **OpenCV** - Captura y procesamiento de video
    * **Face-Recognition** - Detección y reconocimiento facial
    * **DeepFace** - Análisis de emociones con modelos pre-entrenados
    * **CustomTkinter** - Interfaz gráfica moderna y responsive
    * **Pandas & Matplotlib** - Análisis de datos y visualización de gráficos
    * **SQLite & SQLAlchemy** - Base de datos local con ORM
    * **NumPy** - Procesamiento de arrays para embeddings faciales

## 📦 Instalación

1. **Clonar el repositorio:**
    ```bash
    git clone https://github.com/tu_usuario/tu_repositorio.git
    cd tu_repositorio
    ```

2. **Crear un entorno virtual (recomendado):**
    ```bash
    python -m venv venv
    # En Windows:
    venv\Scripts\activate
    # En Linux/Mac:
    source venv/bin/activate
    ```

3. **Instalar dependencias:**
    ```bash
    pip install -r requirements.txt
    ```
    
    **Nota:** La instalación de `dlib` puede requerir dependencias a nivel de sistema (CMake y C++ compiler). Consulta la documentación oficial si encuentras problemas.

## 🎯 Uso

Para ejecutar la aplicación, corre el siguiente comando desde la raíz del proyecto:

```bash
python main.py
```

### Funcionalidades Principales

#### 1. 📝 Registro de Personas
- Inicia la cámara desde el módulo de registro
- Completa el formulario con **nombre**, **apellido** y **cédula de identidad**
- El sistema detectará automáticamente tu rostro
- Presiona "Registrar Persona" para guardar tu perfil
- **Validación:** La cédula debe tener al menos 6 dígitos y ser única

#### 2. 🔍 Reconocimiento en Tiempo Real
- Inicia la cámara desde el módulo de reconocimiento
- Activa la detección para comenzar el análisis
- El sistema identificará personas conocidas (verde) y desconocidas (rojo)
- Se mostrarán las emociones detectadas en español con porcentajes
- **Información mostrada:** Nombre, cédula, emoción y precisión

#### 3. 📊 Reportes y Estadísticas
- **Gráficos Generales:** Selecciona "Todas las personas" para ver distribución por persona
- **Gráficos Individuales:** Selecciona una persona específica para ver sus emociones
- **Tipos de Gráficos:** Barras, Circular, Líneas
- **Colores Únicos:** Cada persona tiene su color distintivo en gráficos generales
- **Leyenda Visual:** Muestra nombres y colores asignados
- **Exportación:** Exporta datos a CSV para análisis externos

#### 4. 🗑️ Gestión de Datos
- **Modificar Personas:** Selecciona una persona y haz clic en "Modificar"
- **Eliminar Personas:** Selecciona una persona y haz clic en "Eliminar"
- **Limpiar Todo:** Botón en la barra principal para eliminar todos los datos
- **Confirmaciones:** Sistema de confirmación para acciones destructivas

## 📁 Estructura del Proyecto

```
sistema_reconocimiento/
│
├── core/
│   ├── __init__.py
│   ├── database.py         # Gestión de base de datos SQLite
│   └── recognition.py      # Motor de reconocimiento facial y emociones
│
├── gui/
│   ├── __init__.py
│   ├── main_window.py      # Ventana principal y navegación
│   ├── registration_frame.py # Registro y gestión de personas
│   ├── detection_frame.py    # Detección en tiempo real
│   └── reports_frame.py      # Reportes y visualizaciones
│
├── assets/
│   └── icon.ico            # Ícono para la aplicación
│
├── main.py                 # Punto de entrada principal
├── requirements.txt        # Lista de dependencias
├── .gitignore              # Archivo para ignorar archivos
├── README.md               # Documentación del proyecto
└── informe.md              # Informe detallado del desarrollo
```

## 🗄️ Base de Datos

El sistema utiliza SQLite con dos tablas principales:

### Tabla: personas
- `id` - Identificador único autoincremental
- `nombre` - Nombre de la persona
- `apellido` - Apellido de la persona
- `cedula` - Cédula de identidad única (mínimo 6 dígitos)
- `embedding` - Vector de características faciales (BLOB)
- `fecha_registro` - Fecha y hora del registro

### Tabla: detecciones
- `id` - Identificador único de la detección
- `persona_id` - ID de la persona detectada (NULL si es desconocida)
- `emocion` - Emoción detectada en español
- `confianza` - Nivel de confianza de la predicción (0.0-1.0)
- `timestamp` - Fecha y hora de la detección

## ⚙️ Configuración

### Umbral de Reconocimiento
El sistema utiliza un umbral de similitud de 0.6 para el reconocimiento facial. Este valor puede ajustarse en el archivo `core/recognition.py`:

```python
self.face_tolerance = 0.6  # Ajustar según necesidades
```

### Modelos de Emociones
El sistema utiliza DeepFace con el backend OpenCV por defecto. Los modelos pueden configurarse en:

```python
self.emotion_models = ['emotion']
self.emotion_backends = ['opencv']
```

### Optimizaciones de Rendimiento
- **Frame Skipping:** Procesa cada 3 frames para mejor rendimiento
- **Cache de Emociones:** Evita análisis repetitivos del mismo rostro
- **FPS Reducido:** ~20 FPS para mejor estabilidad
- **Actualización de UI:** Cada 0.5 segundos para reducir carga

## 🎨 Sistema de Colores

### Paleta de Colores por Persona (Gráficos Generales)
1. **Persona 1**: Rojo coral (#FF6B6B)
2. **Persona 2**: Turquesa (#4ECDC4)
3. **Persona 3**: Azul cielo (#45B7D1)
4. **Persona 4**: Verde menta (#96CEB4)
5. **Persona 5**: Amarillo suave (#FFEAA7)
6. **Y así sucesivamente...**

### Colores por Emoción (Gráficos Individuales)
- **Enojado**: Rojo coral (#FF6B6B)
- **Disgusto**: Turquesa (#4ECDC4)
- **Miedo**: Azul cielo (#45B7D1)
- **Felicidad**: Verde menta (#96CEB4)
- **Tristeza**: Amarillo suave (#FFEAA7)
- **Sorpresa**: Violeta (#DDA0DD)
- **Neutral**: Verde agua (#98D8C8)

## 🔧 Solución de Problemas

### Error de Instalación de dlib
Si encuentras problemas instalando `dlib`, especialmente en Windows:

1. Instala Visual Studio Build Tools
2. Instala CMake
3. Ejecuta: `pip install cmake`
4. Luego: `pip install dlib`

### Problemas con la Cámara
- Verifica que la cámara no esté siendo usada por otra aplicación
- Prueba diferentes índices de cámara si tienes múltiples dispositivos
- En Windows, ejecuta como administrador si hay problemas de permisos
- Verifica la configuración de privacidad de la cámara en Windows

### Rendimiento
- El análisis de emociones puede ser computacionalmente intensivo
- Considera reducir la resolución de la cámara si experimentas lag
- Cierra otras aplicaciones que puedan estar usando la CPU intensivamente
- El sistema incluye optimizaciones automáticas de rendimiento

### Base de Datos
- Si hay problemas con la base de datos, elimina `facial_recognition.db` para reiniciar
- El sistema creará automáticamente una nueva base de datos
- Los datos se migran automáticamente entre versiones

## 🚀 Características Avanzadas

### Migración Automática de Datos
- El sistema migra automáticamente datos de versiones anteriores
- Cambio de email a cédula de identidad sin pérdida de datos
- Respaldos automáticos antes de migraciones importantes

### Interfaz Responsive
- Diseño moderno con CustomTkinter
- Tema oscuro por defecto
- Botones con estados visuales claros
- Confirmaciones de seguridad para acciones destructivas

### Exportación de Datos
- Exportación completa a CSV con nombres y cédulas
- Formato compatible con Excel y otras herramientas
- Incluye timestamps y niveles de confianza

## 🤝 Contribuciones

Las contribuciones son bienvenidas. Por favor:

1. Fork el proyecto
2. Crea una rama para tu feature (`git checkout -b feature/AmazingFeature`)
3. Commit tus cambios (`git commit -m 'Add some AmazingFeature'`)
4. Push a la rama (`git push origin feature/AmazingFeature`)
5. Abre un Pull Request

## 📄 Licencia

Este proyecto está bajo la Licencia MIT. Ver el archivo `LICENSE` para más detalles.

## 📞 Contacto

Para preguntas o sugerencias, por favor contacta a [tu_email@ejemplo.com]

---

**Nota:** Este sistema está diseñado para fines educativos y de investigación. Asegúrate de cumplir con las leyes de privacidad locales al usar reconocimiento facial.

## 📈 Versiones

### v2.0 - Versión Actual
- ✅ Sistema de cédula de identidad
- ✅ Gestión completa de personas (modificar/eliminar)
- ✅ Colores únicos por persona en gráficos
- ✅ Limpieza completa de datos
- ✅ Optimizaciones de rendimiento
- ✅ Interfaz mejorada con confirmaciones

### v1.0 - Versión Inicial
- ✅ Reconocimiento facial básico
- ✅ Análisis de emociones
- ✅ Sistema de reportes básico
- ✅ Exportación CSV