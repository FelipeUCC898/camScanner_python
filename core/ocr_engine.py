"""
Optional OCR module for text recognition
"""
import cv2
import pytesseract
from PIL import Image
import numpy as np


class OCREngine:
    def __init__(self, lang='eng'):
        self.lang = lang
        self.ocr_enabled = True
    
    def add_ocr_data(self, image, image_path):
        """
        Add OCR data to image (currently just performs OCR, can be extended)
        """
        if not self.ocr_enabled:
            return image
        
        try:
            # Perform OCR
            text = self._perform_ocr(image)
            
            # You can add text to PDF metadata or create searchable PDF
            # For now, we just print detected text
            if text.strip():
                print(f"OCR detected text in {image_path.name}: {text[:100]}...")
            else:
                print(f"No text detected in {image_path.name}")
                
        except Exception as e:
            print(f"OCR error for {image_path}: {str(e)}")
        
        return image
    
    def _perform_ocr(self, image):
        """Perform OCR on the image"""
        # Convert to PIL Image for pytesseract
        pil_image = Image.fromarray(image)
        
        # Configure tesseract
        custom_config = r'--oem 3 --psm 6'
        
        # Perform OCR
        text = pytesseract.image_to_string(pil_image, lang=self.lang, config=custom_config)
        
        return text
    
    def get_ocr_data(self, image):
        """Get detailed OCR data"""
        pil_image = Image.fromarray(image)
        custom_config = r'--oem 3 --psm 6'
        
        ocr_data = pytesseract.image_to_data(pil_image, output_type=pytesseract.Output.DICT,
                                           lang=self.lang, config=custom_config)
        return ocr_data