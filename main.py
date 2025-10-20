#!/usr/bin/env python3
"""
CamScanner Clone - Procesador por Lotes de Imágenes a PDFs Individuales
"""
import argparse
import sys
from pathlib import Path

# Importar input_manager primero para que configure HEIC
from core.input_manager import InputManager
from core.image_processor import ImageProcessor
from core.pdf_generator import PDFGenerator

print("🚀 CamScanner Clone - Generador de PDFs Individuales")

def process_images_individual(input_folder, output_folder=None, deskew=True):
    """
    Procesar imágenes y crear un PDF individual para cada una
    """
    print("🔄 Iniciando procesamiento de PDFs individuales...")
    print(f"📁 Carpeta de entrada: {input_folder}")
    print(f"🎯 Enderezar documentos: {'Sí' if deskew else 'No'}")
    
    # Si no se especifica carpeta de salida, usar la misma carpeta de entrada
    if output_folder is None:
        output_folder = input_folder
    else:
        output_path = Path(output_folder)
        output_path.mkdir(parents=True, exist_ok=True)
    
    print(f"📂 Carpeta de salida: {output_folder}")
    
    # Inicializar componentes
    input_manager = InputManager()
    image_processor = ImageProcessor()
    pdf_generator = PDFGenerator()
    
    # Configurar enderezado de documentos
    image_processor.deskew_enabled = deskew
    
    try:
        # Obtener archivos de imagen
        image_files = input_manager.get_image_files(input_folder)
        if not image_files:
            print("❌ No se encontraron imágenes en la carpeta")
            return False
        
        print(f"📷 Encontradas {len(image_files)} imágenes")
        
        successful_conversions = 0
        
        # Procesar cada imagen individualmente
        for i, image_path in enumerate(image_files, 1):
            print(f"\n🔄 Procesando {i}/{len(image_files)}: {image_path.name}")
            
            try:
                # Cargar imagen
                image = input_manager.load_image(image_path)
                if image is None:
                    print(f"⚠️  Saltando {image_path.name} - no se pudo cargar")
                    continue
                
                # Procesar imagen
                processed_image = image_processor.process_image(image)
                
                # Crear nombre del PDF (mismo nombre pero con extensión .pdf)
                pdf_name = f"{image_path.stem}_escaneado.pdf"
                pdf_path = Path(output_folder) / pdf_name
                
                # Generar PDF individual
                success = pdf_generator.generate_single_pdf(processed_image, pdf_path)
                
                if success:
                    successful_conversions += 1
                    print(f"✅ PDF creado: {pdf_name}")
                else:
                    print(f"❌ Error creando PDF para {image_path.name}")
                
            except Exception as e:
                print(f"❌ Error procesando {image_path.name}: {str(e)}")
                continue
        
        # Resumen final
        print(f"\n🎉 PROCESO COMPLETADO!")
        print(f"✅ {successful_conversions}/{len(image_files)} PDFs creados exitosamente")
        print(f"📂 Carpeta de salida: {output_folder}")
        
        return successful_conversions > 0
            
    except Exception as e:
        print(f"💥 Error general: {str(e)}")
        return False


def main():
    parser = argparse.ArgumentParser(
        description='CamScanner Clone - Crea un PDF individual para cada imagen'
    )
    parser.add_argument('--input', type=str, required=False, 
                       help='Carpeta con imágenes de entrada')
    parser.add_argument('--output', type=str, required=False,
                       help='Carpeta para PDFs de salida (opcional)')
    parser.add_argument('--no-deskew', action='store_true',
                       help='Desactivar enderezado de documentos')
    parser.add_argument('--gui', action='store_true',
                       help='Abrir interfaz gráfica')
    
    args = parser.parse_args()
    
    # Si se solicita GUI o no hay argumentos, abrir interfaz gráfica
    if args.gui or (not args.input and len(sys.argv) == 1):
        from ui.gui import launch_gui
        launch_gui()
        return
    
    # Procesamiento por línea de comandos
    if not args.input:
        print("❌ Se requiere --input o --gui")
        parser.print_help()
        return 1
    
    # Procesar imágenes individualmente
    success = process_images_individual(args.input, args.output, not args.no_deskew)
    
    if success:
        return 0
    else:
        return 1


if __name__ == "__main__":
    sys.exit(main())