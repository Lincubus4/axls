import os
import shutil
import zipfile
from flask import Flask, render_template, request, send_file, jsonify
from werkzeug.utils import secure_filename
import pandas as pd
from datetime import datetime

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['OUTPUT_FOLDER'] = 'output'
app.config['MAX_CONTENT_LENGTH'] = 500 * 1024 * 1024  # 500MB max-limit

ALLOWED_EXTENSIONS = {'txt', 'zip'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def clean_folders():
    """Limpiar carpetas de uploads y output"""
    for folder in [app.config['UPLOAD_FOLDER'], app.config['OUTPUT_FOLDER']]:
        if os.path.exists(folder):
            shutil.rmtree(folder)
        os.makedirs(folder)

def txt_to_xlsx(txt_path, xlsx_path):
    """Convertir un archivo TXT a XLSX detectando el delimitador"""
    try:
        # Leer TXT con diferentes encodings
        encodings = ['utf-8', 'latin-1', 'iso-8859-1', 'cp1252']
        df = None
        
        # Detectar delimitador común (tab, coma, punto y coma, pipe, espacios múltiples)
        delimiters = ['\t', ',', ';', '|', r'\s+']
        
        for encoding in encodings:
            for delimiter in delimiters:
                try:
                    # Configuración para mejor lectura
                    df = pd.read_csv(
                        txt_path, 
                        encoding=encoding, 
                        sep=delimiter,
                        skipinitialspace=True,  # Eliminar espacios al inicio
                        skip_blank_lines=True,  # Saltar líneas vacías
                        engine='python' if delimiter == r'\s+' else 'c'
                    )
                    
                    # Verificar que tenga más de una columna (buen indicador de delimitador correcto)
                    if len(df.columns) > 1:
                        print(f"Archivo {txt_path} leído con encoding {encoding} y delimitador '{delimiter}'")
                        print(f"Columnas detectadas: {list(df.columns)}")
                        break
                except (UnicodeDecodeError, pd.errors.ParserError):
                    continue
                except Exception as e:
                    print(f"Error leyendo con {encoding} y delimitador '{delimiter}': {str(e)}")
                    continue
            
            if df is not None and len(df.columns) > 1:
                break
        
        # Si no se detectó correctamente, intentar leer línea por línea
        if df is None or len(df.columns) <= 1:
            print(f"Intentando leer como texto plano")
            with open(txt_path, 'r', encoding='utf-8', errors='ignore') as f:
                lines = f.readlines()
            df = pd.DataFrame({'Contenido': [line.strip() for line in lines if line.strip()]})
        
        # Limpiar nombres de columnas (eliminar espacios extra y saltos de línea)
        df.columns = df.columns.str.strip().str.replace('\n', ' ').str.replace('\r', '')
        
        # Rellenar valores vacíos con 0
        df = df.fillna(0)
        
        # Reemplazar cadenas vacías con 0
        df = df.replace(r'^\s*$', 0, regex=True)
        
        # Guardar como XLSX con formato
        with pd.ExcelWriter(xlsx_path, engine='openpyxl') as writer:
            df.to_excel(writer, index=False, sheet_name='Datos')
            
            # Ajustar el ancho de las columnas
            worksheet = writer.sheets['Datos']
            for idx, col in enumerate(df.columns):
                max_length = max(
                    df[col].astype(str).apply(len).max(),
                    len(str(col))
                ) + 2
                worksheet.column_dimensions[chr(65 + idx)].width = min(max_length, 50)
        
        print(f"Archivo guardado exitosamente en {xlsx_path}")
        return True
    except Exception as e:
        print(f"Error convirtiendo {txt_path}: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

def process_txt_file(file_path, output_base):
    """Procesar un solo archivo TXT"""
    filename = os.path.basename(file_path)
    xlsx_filename = filename.rsplit('.', 1)[0] + '.xlsx'
    xlsx_path = os.path.join(output_base, xlsx_filename)
    
    os.makedirs(output_base, exist_ok=True)
    return txt_to_xlsx(file_path, xlsx_path)

def process_zip_file(zip_path, output_base):
    """Procesar archivo ZIP manteniendo la estructura de carpetas"""
    results = {'success': 0, 'failed': 0, 'files': []}
    
    try:
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            # Extraer todos los archivos
            extract_path = os.path.join(app.config['UPLOAD_FOLDER'], 'extracted')
            print(f"Extrayendo ZIP a: {extract_path}")
            zip_ref.extractall(extract_path)
            
            # Buscar todos los archivos TXT recursivamente
            for root, dirs, files in os.walk(extract_path):
                for file in files:
                    if file.lower().endswith('.txt'):
                        txt_path = os.path.join(root, file)
                        print(f"Procesando TXT: {txt_path}")
                        
                        # Calcular la ruta relativa para mantener la estructura
                        rel_path = os.path.relpath(root, extract_path)
                        
                        # Crear la misma estructura en output
                        if rel_path == '.':
                            output_dir = output_base
                        else:
                            output_dir = os.path.join(output_base, rel_path)
                        
                        os.makedirs(output_dir, exist_ok=True)
                        
                        # Convertir TXT a XLSX
                        xlsx_filename = file.rsplit('.', 1)[0] + '.xlsx'
                        xlsx_path = os.path.join(output_dir, xlsx_filename)
                        
                        if txt_to_xlsx(txt_path, xlsx_path):
                            results['success'] += 1
                            results['files'].append(os.path.join(rel_path, xlsx_filename) if rel_path != '.' else xlsx_filename)
                        else:
                            results['failed'] += 1
    except Exception as e:
        print(f"Error procesando ZIP: {str(e)}")
        import traceback
        traceback.print_exc()
    
    return results

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    # Limpiar carpetas antes de procesar
    clean_folders()
    
    if 'file' not in request.files:
        return jsonify({'error': 'No se encontró ningún archivo'}), 400
    
    file = request.files['file']
    
    if file.filename == '':
        return jsonify({'error': 'No se seleccionó ningún archivo'}), 400
    
    if not allowed_file(file.filename):
        return jsonify({'error': 'Tipo de archivo no permitido. Solo TXT o ZIP'}), 400
    
    try:
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        # Timestamp para el nombre del archivo de salida
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        if filename.lower().endswith('.txt'):
            # Procesar archivo TXT individual
            output_dir = os.path.join(app.config['OUTPUT_FOLDER'], 'converted')
            os.makedirs(output_dir, exist_ok=True)
            
            if process_txt_file(filepath, output_dir):
                # Crear ZIP con el resultado
                output_zip = os.path.join(app.config['OUTPUT_FOLDER'], f'converted_{timestamp}.zip')
                with zipfile.ZipFile(output_zip, 'w', zipfile.ZIP_DEFLATED) as zipf:
                    xlsx_file = os.path.join(output_dir, filename.rsplit('.', 1)[0] + '.xlsx')
                    zipf.write(xlsx_file, os.path.basename(xlsx_file))
                
                return jsonify({
                    'success': True,
                    'message': '1 archivo TXT convertido exitosamente',
                    'download_url': f'/download/{os.path.basename(output_zip)}'
                })
            else:
                return jsonify({'error': 'Error al convertir el archivo TXT'}), 500
        
        elif filename.lower().endswith('.zip'):
            # Procesar archivo ZIP
            output_dir = os.path.join(app.config['OUTPUT_FOLDER'], 'converted')
            results = process_zip_file(filepath, output_dir)
            
            if results['success'] > 0:
                # Crear ZIP con todos los resultados manteniendo la estructura
                output_zip = os.path.join(app.config['OUTPUT_FOLDER'], f'converted_{timestamp}.zip')
                with zipfile.ZipFile(output_zip, 'w', zipfile.ZIP_DEFLATED) as zipf:
                    for root, dirs, files in os.walk(output_dir):
                        for file in files:
                            file_path = os.path.join(root, file)
                            arcname = os.path.relpath(file_path, output_dir)
                            zipf.write(file_path, arcname)
                
                message = f'{results["success"]} archivo(s) convertido(s) exitosamente'
                if results['failed'] > 0:
                    message += f', {results["failed"]} fallaron'
                
                return jsonify({
                    'success': True,
                    'message': message,
                    'files': results['files'],
                    'download_url': f'/download/{os.path.basename(output_zip)}'
                })
            else:
                return jsonify({'error': 'No se pudo convertir ningún archivo'}), 500
    
    except Exception as e:
        return jsonify({'error': f'Error al procesar el archivo: {str(e)}'}), 500

@app.route('/download/<filename>')
def download_file(filename):
    filepath = os.path.join(app.config['OUTPUT_FOLDER'], filename)
    if os.path.exists(filepath):
        return send_file(filepath, as_attachment=True, download_name=filename)
    return jsonify({'error': 'Archivo no encontrado'}), 404

if __name__ == '__main__':
    # Crear carpetas si no existen
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    os.makedirs(app.config['OUTPUT_FOLDER'], exist_ok=True)
    
    app.run(debug=True, host='0.0.0.0', port=5000)
