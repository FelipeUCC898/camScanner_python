"""
Module for generating PDF from processed images
"""
import img2pdf
from PIL import Image
import cv2
import numpy as np
from pathlib import Path


class PDFGenerator:
    def __init__(self):
        self.default_dpi = 300
    
    def generate_single_pdf(self, image, output_path):
        """
        Generate a single PDF from one image
        """
        try:
            # Convert OpenCV image to PIL Image
            pil_image = self._cv2_to_pil(image)
            
            # Generate PDF
            with open(output_path, "wb") as f:
                f.write(img2pdf.convert([self._pil_to_bytes(pil_image)]))
            print(f"✅ PDF individual creado: {output_path}")
            return True
            
        except Exception as e:
            print(f"❌ Error generando PDF individual {output_path}: {str(e)}")
            return False
    
    def generate_pdf(self, images, output_path):
        """
        Generate PDF from list of processed images (múltiples imágenes en un PDF)
        """
        if not images:
            raise ValueError("❌ No hay imágenes para convertir a PDF")
        
        # Convert OpenCV images to PIL Images
        pil_images = []
        for i, cv_image in enumerate(images):
            try:
                pil_image = self._cv2_to_pil(cv_image)
                pil_images.append(pil_image)
            except Exception as e:
                print(f"⚠️  Error convirtiendo imagen {i}: {str(e)}")
                continue
        
        if not pil_images:
            raise ValueError("❌ No hay imágenes válidas para PDF")
        
        # Generate PDF
        try:
            with open(output_path, "wb") as f:
                f.write(img2pdf.convert([self._pil_to_bytes(img) for img in pil_images]))
            print(f"✅ PDF múltiple creado: {output_path}")
            
        except Exception as e:
            print(f"❌ Error generando PDF: {str(e)}")
            # Fallback: Use PIL to create PDF
            self._generate_pdf_pil_fallback(pil_images, output_path)
    
    def _cv2_to_pil(self, cv_image):
        """Convert OpenCV image to PIL Image"""
        # If image is binary, convert to RGB
        if len(cv_image.shape) == 2:
            # Scale to 0-255 if needed
            if cv_image.dtype == np.bool_ or cv_image.max() <= 1:
                cv_image = (cv_image * 255).astype(np.uint8)
            cv_image = cv2.cvtColor(cv_image, cv2.COLOR_GRAY2RGB)
        else:
            cv_image = cv2.cvtColor(cv_image, cv2.COLOR_BGR2RGB)
        
        return Image.fromarray(cv_image)
    
    def _pil_to_bytes(self, pil_image):
        """Convert PIL Image to bytes for img2pdf"""
        from io import BytesIO
        
        # Convert to RGB if necessary
        if pil_image.mode != 'RGB':
            pil_image = pil_image.convert('RGB')
            
        img_byte_arr = BytesIO()
        pil_image.save(img_byte_arr, format='JPEG', quality=90, dpi=(self.default_dpi, self.default_dpi))
        img_byte_arr.seek(0)
        return img_byte_arr.getvalue()
    
    def _generate_pdf_pil_fallback(self, pil_images, output_path):
        """Fallback PDF generation using PIL"""
        try:
            if len(pil_images) == 1:
                pil_images[0].save(output_path, "PDF", resolution=100.0)
            else:
                pil_images[0].save(
                    output_path, "PDF", resolution=100.0,
                    save_all=True, append_images=pil_images[1:]
                )
            print(f"✅ PDF generado (método alternativo): {output_path}")
        except Exception as e:
            print(f"❌ Método alternativo también falló: {str(e)}")
            raise