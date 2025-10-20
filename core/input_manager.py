"""
Module for handling image input and file management with HEIC support
"""
import os
import subprocess
import tempfile
from pathlib import Path
import cv2
import numpy as np
from PIL import Image

# Configurar soporte HEIC con pillow-heif
try:
    import pillow_heif
    # Registrar el opener para HEIC con PIL
    pillow_heif.register_heif_opener()
    HEIC_AVAILABLE = True
    HEIC_LIBRARY = "pillow-heif"
    print("✅ Soporte HEIC activado (pillow-heif)")
except ImportError:
    try:
        import pyheif
        HEIC_AVAILABLE = True
        HEIC_LIBRARY = "pyheif"
        print("✅ Soporte HEIC activado (pyheif)")
    except ImportError:
        HEIC_AVAILABLE = False
        HEIC_LIBRARY = None
        print("ℹ️  No se encontró soporte para HEIC")


class InputManager:
    def __init__(self):
        self.supported_formats = {'.jpg', '.jpeg', '.png', '.bmp', '.tiff'}
        if HEIC_AVAILABLE:
            self.supported_formats.add('.heic')
            self.supported_formats.add('.HEIC')
    
    def get_image_files(self, folder_path):
        """
        Get all image files from the specified folder
        """
        folder = Path(folder_path)
        if not folder.exists():
            raise ValueError(f"❌ La carpeta no existe: {folder_path}")
        
        image_files = []
        for ext in self.supported_formats:
            image_files.extend(folder.glob(f'*{ext}'))
            image_files.extend(folder.glob(f'*{ext.upper()}'))
        
        # Mostrar información sobre archivos HEIC
        heic_files = [f for f in image_files if f.suffix.lower() == '.heic']
        if heic_files:
            if HEIC_AVAILABLE:
                print(f"📱 Se encontraron {len(heic_files)} archivos HEIC (iPhone) - SERÁN PROCESADOS")
            else:
                print(f"📱 Se encontraron {len(heic_files)} archivos HEIC (iPhone) - NO SERÁN PROCESADOS")
        
        # Sort files naturally
        image_files.sort(key=lambda x: self.natural_sort_key(x.name))
        return image_files
    
    def natural_sort_key(self, filename):
        """
        Natural sorting key for filenames
        """
        import re
        return [int(text) if text.isdigit() else text.lower()
                for text in re.split(r'(\d+)', filename)]
    
    def load_image(self, image_path):
        """
        Load image from file path, handling different formats including HEIC
        """
        image_path = Path(image_path)
        
        try:
            # Verificar si es HEIC
            if image_path.suffix.lower() in ['.heic']:
                if not HEIC_AVAILABLE:
                    print(f"❌ No se puede cargar {image_path.name} - soporte HEIC no disponible")
                    return None
                return self._load_heic_image(image_path)
            else:
                # Handle other image formats
                return self._load_standard_image(image_path)
        except Exception as e:
            print(f"❌ Error cargando imagen {image_path}: {str(e)}")
            return None
    
    def _load_standard_image(self, image_path):
        """Load standard image formats using OpenCV"""
        image = cv2.imread(str(image_path))
        if image is None:
            # Fallback con PIL para formatos que OpenCV no soporta bien
            try:
                pil_image = Image.open(image_path)
                # Convertir a RGB si es necesario
                if pil_image.mode != 'RGB':
                    pil_image = pil_image.convert('RGB')
                image = cv2.cvtColor(np.array(pil_image), cv2.COLOR_RGB2BGR)
            except Exception as e:
                raise ValueError(f"No se pudo cargar la imagen {image_path}: {str(e)}")
        return image
    
    def _load_heic_image(self, image_path):
        """Load HEIC images using available method"""
        try:
            if HEIC_LIBRARY == "pillow-heif":
                return self._load_heic_pillow_heif(image_path)
            elif HEIC_LIBRARY == "pyheif":
                return self._load_heic_pyheif(image_path)
            else:
                return None
                
        except Exception as e:
            print(f"❌ Error procesando HEIC {image_path}: {str(e)}")
            return None
    
    def _load_heic_pillow_heif(self, image_path):
        """Load HEIC using pillow-heif"""
        try:
            # Con pillow-heif, PIL puede abrir HEIC directamente
            pil_image = Image.open(image_path)
            
            # Convertir a RGB si es necesario
            if pil_image.mode != 'RGB':
                pil_image = pil_image.convert('RGB')
            
            # Convertir a OpenCV format
            image_cv = cv2.cvtColor(np.array(pil_image), cv2.COLOR_RGB2BGR)
            print(f"✅ HEIC cargado correctamente: {image_path.name}")
            return image_cv
            
        except Exception as e:
            print(f"❌ Error cargando HEIC con pillow-heif {image_path}: {str(e)}")
            return None
    
    def _load_heic_pyheif(self, image_path):
        """Load HEIC using pyheif"""
        try:
            import pyheif
            
            heif_file = pyheif.read(str(image_path))
            image = Image.frombytes(
                heif_file.mode, 
                heif_file.size, 
                heif_file.data,
                "raw",
                heif_file.mode,
                heif_file.stride,
            )
            
            # Convertir a RGB si es necesario
            if image.mode != 'RGB':
                image = image.convert('RGB')
            
            # Convert PIL Image to OpenCV format
            image_cv = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)
            print(f"✅ HEIC cargado: {image_path.name}")
            return image_cv
            
        except Exception as e:
            print(f"❌ Error con pyheif: {str(e)}")
            return None