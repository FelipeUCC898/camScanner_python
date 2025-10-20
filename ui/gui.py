"""
Interfaz gráfica para CamScanner Clone - PDFs Individuales
"""
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import threading
from pathlib import Path
import sys
import os

# Agregar el directorio core al path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from core.input_manager import InputManager
from core.image_processor import ImageProcessor
from core.pdf_generator import PDFGenerator


class CamScannerGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("CamScanner Clone - PDFs Individuales")
        self.root.geometry("650x400")
        self.root.resizable(True, True)
        
        # Variables
        self.input_folder = tk.StringVar()
        self.output_folder = tk.StringVar()
        self.use_same_folder = tk.BooleanVar(value=True)
        self.processing = False
        
        self.setup_ui()
    
    def setup_ui(self):
        """Configurar la interfaz de usuario"""
        # Frame principal
        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        
        # Configurar grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        
        # Título
        title_label = ttk.Label(
            main_frame, 
            text="🖨️ CamScanner Clone - PDFs Individuales", 
            font=("Arial", 16, "bold")
        )
        title_label.grid(row=0, column=0, columnspan=3, pady=(0, 15))
        
        subtitle_label = ttk.Label(
            main_frame,
            text="Crea un PDF escaneado para cada imagen individual",
            font=("Arial", 10)
        )
        subtitle_label.grid(row=1, column=0, columnspan=3, pady=(0, 20))
        
        # Sección de entrada
        input_frame = ttk.LabelFrame(main_frame, text="📁 Carpeta de Imágenes", padding="10")
        input_frame.grid(row=2, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 10))
        input_frame.columnconfigure(1, weight=1)
        
        ttk.Label(input_frame, text="Carpeta con imágenes:").grid(
            row=0, column=0, sticky=tk.W, pady=5
        )
        
        ttk.Entry(input_frame, textvariable=self.input_folder, width=50).grid(
            row=0, column=1, pady=5, padx=5, sticky=(tk.W, tk.E)
        )
        
        ttk.Button(input_frame, text="Examinar", command=self.browse_input_folder).grid(
            row=0, column=2, pady=5
        )
        
        # Sección de salida
        output_frame = ttk.LabelFrame(main_frame, text="📂 Carpeta para PDFs", padding="10")
        output_frame.grid(row=3, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 10))
        output_frame.columnconfigure(1, weight=1)
        
        # Checkbox para usar misma carpeta
        ttk.Checkbutton(
            output_frame, 
            text="Usar misma carpeta de imágenes", 
            variable=self.use_same_folder,
            command=self.toggle_output_folder
        ).grid(row=0, column=0, columnspan=3, sticky=tk.W, pady=(0, 8))
        
        ttk.Label(output_frame, text="Carpeta para PDFs:").grid(
            row=1, column=0, sticky=tk.W, pady=5
        )
        
        self.output_entry = ttk.Entry(output_frame, textvariable=self.output_folder, width=50, state='disabled')
        self.output_entry.grid(row=1, column=1, pady=5, padx=5, sticky=(tk.W, tk.E))
        
        self.output_button = ttk.Button(output_frame, text="Examinar", command=self.browse_output_folder, state='disabled')
        self.output_button.grid(row=1, column=2, pady=5)
        
        # Opciones de procesamiento
        options_frame = ttk.LabelFrame(main_frame, text="⚙️ Opciones de Procesamiento", padding="10")
        options_frame.grid(row=4, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 20))
        self.deskew_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(
        options_frame, 
        text="Enderezar documento (corrección de perspectiva)", 
        variable=self.deskew_var
        ).grid(row=3, column=0, sticky=tk.W, pady=2)

        
        self.auto_crop_var = tk.BooleanVar(value=True)
        self.enhance_contrast_var = tk.BooleanVar(value=True)
        self.denoise_var = tk.BooleanVar(value=True)
        
        ttk.Checkbutton(
            options_frame, 
            text="Recorte automático de documento", 
            variable=self.auto_crop_var
        ).grid(row=0, column=0, sticky=tk.W, pady=2)
        
        ttk.Checkbutton(
            options_frame, 
            text="Mejorar contraste y nitidez", 
            variable=self.enhance_contrast_var
        ).grid(row=1, column=0, sticky=tk.W, pady=2)
        
        ttk.Checkbutton(
            options_frame, 
            text="Reducir ruido", 
            variable=self.denoise_var
        ).grid(row=2, column=0, sticky=tk.W, pady=2)
        
        # Botón de procesamiento
        self.process_button = ttk.Button(
            main_frame, 
            text="🚀 Crear PDFs Individuales", 
            command=self.process_images,
            style="Accent.TButton"
        )
        self.process_button.grid(row=5, column=0, columnspan=3, pady=15)
        
        # Barra de progreso
        self.progress = ttk.Progressbar(
            main_frame, 
            mode='indeterminate',
            length=400
        )
        self.progress.grid(row=6, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=5)
        
        # Etiqueta de estado
        self.status_label = ttk.Label(
            main_frame, 
            text="Selecciona una carpeta con imágenes para comenzar",
            font=("Arial", 9)
        )
        self.status_label.grid(row=7, column=0, columnspan=3, pady=5)
        
        # Información
        info_label = ttk.Label(
            main_frame,
            text="💡 Cada imagen se convertirá en: nombre_original_escaneado.pdf",
            font=("Arial", 8),
            foreground="gray"
        )
        info_label.grid(row=8, column=0, columnspan=3, pady=(10, 0))
    
    def toggle_output_folder(self):
        """Habilitar/deshabilitar selección de carpeta de salida"""
        if self.use_same_folder.get():
            self.output_entry.config(state='disabled')
            self.output_button.config(state='disabled')
            self.output_folder.set("")
        else:
            self.output_entry.config(state='normal')
            self.output_button.config(state='normal')
            if not self.output_folder.get() and self.input_folder.get():
                # Sugerir una carpeta por defecto
                input_path = Path(self.input_folder.get())
                suggested_folder = input_path.parent / f"{input_path.name}_pdfs"
                self.output_folder.set(str(suggested_folder))
    
    def browse_input_folder(self):
        """Seleccionar carpeta de entrada"""
        folder = filedialog.askdirectory(title="Seleccionar carpeta con imágenes")
        if folder:
            self.input_folder.set(folder)
            # Si está activado "usar misma carpeta", actualizar salida
            if self.use_same_folder.get():
                self.output_folder.set(folder)
    
    def browse_output_folder(self):
        """Seleccionar carpeta de salida"""
        folder = filedialog.askdirectory(title="Seleccionar carpeta para guardar PDFs")
        if folder:
            self.output_folder.set(folder)
    
    def process_images(self):
        """Iniciar procesamiento de imágenes individuales"""
        if self.processing:
            return
        
        # Validaciones
        if not self.input_folder.get():
            messagebox.showerror("Error", "Por favor selecciona una carpeta con imágenes")
            return
        
        input_path = Path(self.input_folder.get())
        if not input_path.exists():
            messagebox.showerror("Error", f"La carpeta no existe:\n{self.input_folder.get()}")
            return
        
        # Determinar carpeta de salida
        if self.use_same_folder.get():
            output_folder = self.input_folder.get()
        else:
            if not self.output_folder.get():
                messagebox.showerror("Error", "Por favor selecciona una carpeta para los PDFs")
                return
            output_folder = self.output_folder.get()
        
        # Verificar que hay imágenes
        input_manager = InputManager()
        try:
            image_files = input_manager.get_image_files(self.input_folder.get())
            if not image_files:
                messagebox.showerror("Error", "No se encontraron imágenes en la carpeta seleccionada")
                return
        except Exception as e:
            messagebox.showerror("Error", f"No se puede acceder a la carpeta:\n{str(e)}")
            return
        
        # Crear carpeta de salida si no existe y no es la misma
        if not self.use_same_folder.get():
            output_path = Path(output_folder)
            output_path.mkdir(parents=True, exist_ok=True)
        
        # Iniciar procesamiento en hilo separado
        self.processing = True
        self.process_button.config(state='disabled')
        self.progress.start()
        self.status_label.config(text="Iniciando procesamiento de PDFs individuales...")
        
        thread = threading.Thread(target=self.process_images_individual_thread, args=(output_folder,))
        thread.daemon = True
        thread.start()
    
    def process_images_individual_thread(self, output_folder):
        """Procesar imágenes en PDFs individuales en hilo separado"""
        try:
            # Actualizar estado
            self.update_status("Cargando módulos...")
            
            # Inicializar componentes
            input_manager = InputManager()
            image_processor = ImageProcessor()
            pdf_generator = PDFGenerator()
            
            # Configurar opciones
            image_processor.auto_crop_enabled = self.auto_crop_var.get()
            image_processor.enhance_contrast = self.enhance_contrast_var.get()
            image_processor.denoise_enabled = self.denoise_var.get()
            image_processor.deskew_enabled = self.deskew_var.get()
            
            # Obtener archivos
            self.update_status("Buscando imágenes...")
            image_files = input_manager.get_image_files(self.input_folder.get())
            
            if not image_files:
                self.show_error("No se encontraron imágenes en la carpeta")
                return
            
            self.update_status(f"Encontradas {len(image_files)} imágenes")
            
            successful_conversions = 0
            
            # Procesar cada imagen individualmente
            for i, image_path in enumerate(image_files, 1):
                if not self.processing:  # Permitir cancelación
                    break
                    
                self.update_status(f"Creando PDF {i}/{len(image_files)}: {image_path.name}")
                
                try:
                    # Cargar imagen
                    image = input_manager.load_image(image_path)
                    if image is None:
                        continue
                    
                    # Procesar imagen
                    processed_image = image_processor.process_image(image)
                    
                    # Crear nombre del PDF individual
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
                    print(f"Error procesando {image_path}: {str(e)}")
                    continue
            
            # Resultado final
            if successful_conversions > 0:
                self.root.after(0, self.process_individual_completed, successful_conversions, len(image_files), output_folder)
            else:
                self.show_error("No se crearon PDFs exitosamente")
                
        except Exception as e:
            self.show_error(f"Error durante el procesamiento:\n{str(e)}")
        
        finally:
            self.processing = False
            self.root.after(0, self.processing_finished)
    
    def update_status(self, message):
        """Actualizar mensaje de estado desde el hilo"""
        self.root.after(0, lambda: self.status_label.config(text=message))
    
    def show_error(self, message):
        """Mostrar error desde el hilo"""
        self.root.after(0, lambda: messagebox.showerror("Error", message))
    
    def process_individual_completed(self, successful, total, output_folder):
        """Procesamiento individual completado exitosamente"""
        messagebox.showinfo(
            "✅ Proceso Completado", 
            f"PDFs individuales creados exitosamente!\n\n"
            f"• {successful}/{total} PDFs creados\n"
            f"• Carpeta: {output_folder}\n"
            f"• Formato: nombre_original_escaneado.pdf"
        )
        self.status_label.config(text=f"Proceso completado - {successful} PDFs creados")
    
    def processing_finished(self):
        """Limpieza después del procesamiento"""
        self.process_button.config(state='normal')
        self.progress.stop()


def launch_gui():
    """Lanzar la interfaz gráfica"""
    try:
        root = tk.Tk()
        
        # Configurar estilo moderno si está disponible
        try:
            from tkinter import ttk
            style = ttk.Style()
            style.theme_use('vista')  # Windows
        except:
            pass
        
        app = CamScannerGUI(root)
        root.mainloop()
        
    except Exception as e:
        print(f"Error iniciando la interfaz gráfica: {e}")
        print("Ejecuta con argumentos de línea de comandos:")
        print("python main.py --input [carpeta]")


if __name__ == "__main__":
    launch_gui()