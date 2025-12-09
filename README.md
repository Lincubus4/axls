# 📊 TXT to Excel Converter

Aplicación web para convertir archivos TXT a formato Excel (XLSX), manteniendo la estructura de carpetas cuando se trabaja con archivos comprimidos ZIP.

## 🌟 Características

- ✅ **Conversión simple**: Convierte archivos TXT individuales a XLSX
- ✅ **Procesamiento por lotes**: Sube un archivo ZIP con múltiples TXT
- ✅ **Mantiene estructura**: Preserva la jerarquía de carpetas del ZIP original
- ✅ **Detección automática**: Detecta delimitadores (tab, coma, punto y coma, pipe)
- ✅ **Interfaz moderna**: Diseño intuitivo con drag & drop
- ✅ **Soporte de codificaciones**: Maneja UTF-8, Latin-1, ISO-8859-1, CP1252
- ✅ **Descarga automática**: Genera un ZIP con todos los archivos convertidos

## 📋 Requisitos Previos

- Python 3.8 o superior
- pip (gestor de paquetes de Python)

## 🚀 Instalación

1. **Clona o descarga este repositorio**

2. **Crea un entorno virtual (recomendado)**
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # En Linux/Mac
   # o
   venv\Scripts\activate  # En Windows
   ```

3. **Instala las dependencias**
   ```bash
   pip install -r requirements.txt
   ```

## 💻 Uso

1. **Inicia la aplicación**
   ```bash
   python app.py
   ```

2. **Abre tu navegador**
   
   Visita: `http://localhost:5000`

3. **Sube tu archivo**
   - Arrastra y suelta un archivo TXT o ZIP
   - O haz clic en "Buscar archivo" para seleccionarlo

4. **Convierte y descarga**
   - Haz clic en "Convertir a Excel"
   - Espera a que se procese
   - Descarga el archivo ZIP con los resultados

## 📁 Estructura del Proyecto

```
axls/
├── app.py              # Aplicación Flask principal
├── requirements.txt    # Dependencias de Python
├── templates/
│   └── index.html     # Interfaz web
├── static/
│   └── style.css      # Estilos CSS
├── uploads/           # Carpeta temporal para archivos subidos
└── output/            # Carpeta temporal para archivos convertidos
```

## 🔧 Configuración

Puedes modificar las siguientes configuraciones en `app.py`:

- **MAX_CONTENT_LENGTH**: Tamaño máximo de archivo (por defecto 500MB)
- **UPLOAD_FOLDER**: Carpeta para archivos temporales de subida
- **OUTPUT_FOLDER**: Carpeta para archivos convertidos
- **Puerto**: Cambia el puerto en la línea `app.run(port=5000)`

## 📝 Ejemplos de Uso

### Caso 1: Archivo TXT individual
1. Sube un archivo `datos.txt`
2. La aplicación detecta el delimitador y lo convierte a `datos.xlsx`
3. Descarga un ZIP con el archivo convertido

### Caso 2: ZIP con múltiples TXT
```
mi_archivo.zip
├── datos1.txt
├── carpeta1/
│   ├── datos2.txt
│   └── datos3.txt
└── carpeta2/
    └── datos4.txt
```

Resultado descargado:
```
converted_YYYYMMDD_HHMMSS.zip
├── datos1.xlsx
├── carpeta1/
│   ├── datos2.xlsx
│   └── datos3.xlsx
└── carpeta2/
    └── datos4.xlsx
```

### Delimitadores soportados
- **Tab** (`\t`) - Más común
- **Coma** (`,`)
- **Punto y coma** (`;`)
- **Pipe** (`|`)

Si no se detecta ningún delimitador, el archivo se convierte línea por línea en una sola columna.

## 🛠️ Solución de Problemas

### Error: "No module named 'flask'"
```bash
pip install -r requirements.txt
```

### Error: "Address already in use"
El puerto 5000 está ocupado. Cambia el puerto en `app.py`:
```python
app.run(debug=True, host='0.0.0.0', port=8080)
```

### Error al convertir archivos
- Verifica que el TXT esté bien formado
- Comprueba la codificación del archivo
- Revisa los logs en la terminal para ver qué delimitador detectó

## 🔒 Seguridad

- Los archivos subidos se limpian automáticamente después de cada conversión
- Se validan extensiones de archivo (.txt, .zip)
- Tamaño máximo de archivo limitado a 500MB
- Los nombres de archivo se sanitizan usando `secure_filename`

## 🤝 Contribuciones

Las contribuciones son bienvenidas. Por favor:

1. Haz un Fork del proyecto
2. Crea una rama para tu feature (`git checkout -b feature/AmazingFeature`)
3. Commit tus cambios (`git commit -m 'Add some AmazingFeature'`)
4. Push a la rama (`git push origin feature/AmazingFeature`)
5. Abre un Pull Request

## 📄 Licencia

Este proyecto es de código abierto y está disponible bajo la licencia MIT.

## 👨‍💻 Autor

Creado para facilitar la conversión masiva de archivos TXT a formato Excel.

## 📞 Soporte

Si encuentras algún problema o tienes preguntas:
- Abre un Issue en el repositorio
- Revisa la sección de solución de problemas

---

**¡Disfruta convirtiendo tus archivos TXT a Excel! 🎉**
