"""
Module for image processing and enhancement with improved document detection
"""
import cv2
import numpy as np


class ImageProcessor:
    def __init__(self):
        self.auto_crop_enabled = True
        self.enhance_contrast = True
        self.denoise_enabled = True
        self.deskew_enabled = True
        self.crop_margin = 20  # Margen más conservador
    
    def process_image(self, image):
        """
        Main image processing pipeline for documents
        """
        original = image.copy()
        
        # Paso 1: Detectar y corregir perspectiva del documento
        if self.deskew_enabled:
            deskewed = self._detect_and_deskew_document(image)
            if deskewed is not None:
                image = deskewed
                print("✅ Documento enderezado")
        
        # Convert to grayscale para procesamiento
        gray = self._convert_to_grayscale(image)
        
        # Auto crop document (if enabled) - MEJORADO
        cropped_gray = gray.copy()
        if self.auto_crop_enabled:
            crop_coords = self._improved_auto_crop(gray)
            if crop_coords is not None:
                x1, y1, x2, y2 = crop_coords
                # Aplicar el mismo recorte a la imagen en color y a la escala de grises
                cropped_gray = gray[y1:y2, x1:x2]
                print("✅ Documento recortado inteligentemente")
            else:
                print("⚠️  Usando imagen completa (sin recorte)")
        
        # A partir de aquí trabajar solo con la imagen en escala de grises
        working_image = cropped_gray
        
        # Enhance contrast
        if self.enhance_contrast:
            enhanced = self._enhance_contrast(working_image)
        else:
            enhanced = working_image
        
        # Denoise
        if self.denoise_enabled:
            denoised = self._denoise_image(enhanced)
        else:
            denoised = enhanced
        
        # Final binarization for scanner-like appearance
        final = self._binarize_image(denoised)
        
        return final
    
    def _convert_to_grayscale(self, image):
        """Convert image to grayscale asegurando formato CV_8UC1"""
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        else:
            gray = image
        
        # Asegurar que sea CV_8UC1
        if gray.dtype != np.uint8:
            gray = cv2.convertScaleAbs(gray)
        
        return gray
    
    def _improved_auto_crop(self, gray_image):
        """
        MEJORADO: Detección más inteligente de documentos
        Devuelve coordenadas de recorte en lugar de la imagen recortada
        """
        try:
            # Asegurar que la imagen esté en el formato correcto
            if gray_image.dtype != np.uint8:
                gray_image = cv2.convertScaleAbs(gray_image)
            
            # Método 1: Detección por bordes (para documentos con contraste)
            crop1 = self._crop_by_edges(gray_image)
            
            # Método 2: Detección por contornos (para documentos con fondo uniforme)
            crop2 = self._crop_by_contours(gray_image)
            
            # Método 3: Detección por diferencia de color (solo si tenemos imagen color)
            crop3 = None
            
            # Evaluar qué método dio el mejor resultado
            crops = [crop1, crop2, crop3]
            valid_crops = [c for c in crops if c is not None]
            
            if not valid_crops:
                return None
            
            # Elegir el mejor recorte
            best_crop = self._select_best_crop(valid_crops, gray_image.shape)
            
            return best_crop
                
        except Exception as e:
            print(f"⚠️  Recorte inteligente falló: {str(e)}")
            return None
    
    def _crop_by_edges(self, image):
        """Detección por bordes - mejorado para ser menos agresivo"""
        try:
            # Asegurar formato correcto
            if image.dtype != np.uint8:
                image = cv2.convertScaleAbs(image)
            
            # Aplicar desenfoque para reducir ruido
            blurred = cv2.GaussianBlur(image, (5, 5), 0)
            
            # Detección de bordes adaptativa
            v = np.median(blurred)
            lower = int(max(0, (1.0 - 0.33) * v))
            upper = int(min(255, (1.0 + 0.33) * v))
            edges = cv2.Canny(blurred, lower, upper)
            
            # Operaciones morfológicas para conectar bordes rotos
            kernel = np.ones((3, 3), np.uint8)
            edges = cv2.dilate(edges, kernel, iterations=2)
            edges = cv2.erode(edges, kernel, iterations=1)
            
            # Encontrar contornos
            contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            if not contours:
                return None
            
            # Filtrar contornos por área (eliminar muy pequeños)
            min_area = image.shape[0] * image.shape[1] * 0.1  # 10% del área total
            contours = [c for c in contours if cv2.contourArea(c) > min_area]
            
            if not contours:
                return None
            
            # Combinar todos los contornos significativos
            combined_contour = np.vstack(contours)
            
            # Obtener el rectángulo delimitador de todos los contornos combinados
            x, y, w, h = cv2.boundingRect(combined_contour)
            
            # Agregar margen conservador
            margin = self.crop_margin
            x = max(0, x - margin)
            y = max(0, y - margin)
            w = min(image.shape[1] - x, w + 2 * margin)
            h = min(image.shape[0] - y, h + 2 * margin)
            
            # Verificar que el recorte sea razonable (mínimo 25% del área original)
            original_area = image.shape[0] * image.shape[1]
            crop_area = w * h
            if crop_area < original_area * 0.25:
                return None
                
            return (x, y, x + w, y + h)
            
        except Exception as e:
            print(f"⚠️  Recorte por bordes falló: {str(e)}")
            return None
    
    def _crop_by_contours(self, image):
        """Detección por contornos - mejorado"""
        try:
            # Asegurar formato correcto
            if image.dtype != np.uint8:
                image = cv2.convertScaleAbs(image)
            
            # Binarización adaptativa para encontrar regiones de interés
            binary = cv2.adaptiveThreshold(
                image, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
                cv2.THRESH_BINARY_INV, 11, 2
            )
            
            # Operaciones morfológicas para unir regiones cercanas
            kernel = np.ones((5, 5), np.uint8)
            binary = cv2.morphologyEx(binary, cv2.MORPH_CLOSE, kernel)
            binary = cv2.morphologyEx(binary, cv2.MORPH_OPEN, kernel)
            
            # Encontrar contornos
            contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            if not contours:
                return None
            
            # Filtrar contornos por área
            min_area = image.shape[0] * image.shape[1] * 0.15  # 15% del área total
            significant_contours = [c for c in contours if cv2.contourArea(c) > min_area]
            
            if not significant_contours:
                return None
            
            # Combinar todos los contornos significativos
            if len(significant_contours) > 1:
                combined_contour = np.vstack(significant_contours)
            else:
                combined_contour = significant_contours[0]
            
            # Obtener bounding box
            x, y, w, h = cv2.boundingRect(combined_contour)
            
            # Margen
            margin = self.crop_margin
            x = max(0, x - margin)
            y = max(0, y - margin)
            w = min(image.shape[1] - x, w + 2 * margin)
            h = min(image.shape[0] - y, h + 2 * margin)
            
            return (x, y, x + w, y + h)
            
        except Exception as e:
            print(f"⚠️  Recorte por contornos falló: {str(e)}")
            return None
    
    def _select_best_crop(self, crops, original_shape):
        """Seleccionar el mejor recorte entre varias opciones"""
        original_area = original_shape[0] * original_shape[1]
        best_crop = None
        best_score = 0
        
        for crop in crops:
            x1, y1, x2, y2 = crop
            w = x2 - x1
            h = y2 - y1
            crop_area = w * h
            
            # Puntaje basado en:
            # 1. Área del recorte (queremos capturar la mayor parte posible)
            # 2. Proporción razonable (evitar recortes demasiado estrechos)
            area_score = crop_area / original_area
            
            # Penalizar recortes demasiado estrechos
            aspect_ratio = w / h
            if aspect_ratio < 0.3 or aspect_ratio > 3.0:
                aspect_score = 0.5
            else:
                aspect_score = 1.0
            
            total_score = area_score * aspect_score
            
            if total_score > best_score:
                best_score = total_score
                best_crop = crop
        
        # Solo aceptar recortes que capturen al menos el 30% del área original
        if best_score >= 0.3:
            return best_crop
        else:
            return None
    
    def _detect_and_deskew_document(self, image):
        """
        Detect document boundaries and correct perspective
        """
        try:
            original = image.copy()
            gray = self._convert_to_grayscale(image)
            
            # Asegurar formato correcto
            if gray.dtype != np.uint8:
                gray = cv2.convertScaleAbs(gray)
            
            # Aplicar desenfoque y detección de bordes
            blurred = cv2.GaussianBlur(gray, (5, 5), 0)
            edges = cv2.Canny(blurred, 50, 150)
            
            # Dilatar los bordes para conectar líneas rotas
            kernel = np.ones((5, 5), np.uint8)
            edges = cv2.dilate(edges, kernel, iterations=2)
            edges = cv2.erode(edges, kernel, iterations=1)
            
            # Encontrar contornos
            contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            if not contours:
                return None
            
            # Buscar contornos que parezcan documentos (cuadriláteros)
            document_contour = None
            for contour in sorted(contours, key=cv2.contourArea, reverse=True)[:5]:
                epsilon = 0.02 * cv2.arcLength(contour, True)
                approx = cv2.approxPolyDP(contour, epsilon, True)
                
                if len(approx) == 4:
                    # Verificar que el área sea significativa
                    if cv2.contourArea(contour) > gray.shape[0] * gray.shape[1] * 0.2:
                        document_contour = approx
                        break
            
            if document_contour is None:
                return None
            
            # Ordenar puntos y aplicar transformación de perspectiva
            rect = self._order_points(document_contour.reshape(4, 2))
            width, height = self._get_document_dimensions(rect)
            
            dst = np.array([
                [0, 0],
                [width - 1, 0],
                [width - 1, height - 1],
                [0, height - 1]
            ], dtype="float32")
            
            matrix = cv2.getPerspectiveTransform(rect, dst)
            warped = cv2.warpPerspective(original, matrix, (width, height))
            
            return warped
            
        except Exception as e:
            print(f"⚠️  Corrección de perspectiva falló: {str(e)}")
            return None
    
    def _order_points(self, pts):
        """Ordenar puntos: top-left, top-right, bottom-right, bottom-left"""
        rect = np.zeros((4, 2), dtype="float32")
        s = pts.sum(axis=1)
        rect[0] = pts[np.argmin(s)]
        rect[2] = pts[np.argmax(s)]
        diff = np.diff(pts, axis=1)
        rect[1] = pts[np.argmin(diff)]
        rect[3] = pts[np.argmax(diff)]
        return rect
    
    def _get_document_dimensions(self, rect):
        """Calcular dimensiones del documento"""
        width_a = np.linalg.norm(rect[0] - rect[1])
        width_b = np.linalg.norm(rect[2] - rect[3])
        max_width = max(int(width_a), int(width_b))
        
        height_a = np.linalg.norm(rect[0] - rect[3])
        height_b = np.linalg.norm(rect[1] - rect[2])
        max_height = max(int(height_a), int(height_b))
        
        return max_width, max_height
    
    def _enhance_contrast(self, image):
        """Enhance image contrast using CLAHE - CORREGIDO"""
        try:
            # Asegurar que la imagen sea CV_8UC1
            if image.dtype != np.uint8:
                image = cv2.convertScaleAbs(image)
            
            if len(image.shape) != 2:
                image = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            
            clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
            return clahe.apply(image)
        except Exception as e:
            print(f"⚠️  CLAHE falló, usando equalizeHist: {str(e)}")
            try:
                # Fallback seguro
                if image.dtype != np.uint8:
                    image = cv2.convertScaleAbs(image)
                return cv2.equalizeHist(image)
            except:
                print("⚠️  equalizeHist también falló, devolviendo imagen original")
                return image
    
    def _denoise_image(self, image):
        """Reduce noise while preserving edges - CORREGIDO"""
        try:
            # Asegurar formato correcto
            if image.dtype != np.uint8:
                image = cv2.convertScaleAbs(image)
            
            return cv2.fastNlMeansDenoising(image, None, h=10, 
                                          templateWindowSize=7, searchWindowSize=21)
        except Exception as e:
            print(f"⚠️  Denoising falló: {str(e)}")
            try:
                return cv2.GaussianBlur(image, (3, 3), 0)
            except:
                return image
    
    def _binarize_image(self, image):
        """Convert to binary image for scanner-like appearance - CORREGIDO"""
        try:
            # Asegurar formato correcto
            if image.dtype != np.uint8:
                image = cv2.convertScaleAbs(image)
            
            # Mejorar la calidad antes de binarizar
            kernel = np.ones((1, 1), np.uint8)
            processed = cv2.morphologyEx(image, cv2.MORPH_CLOSE, kernel)
            
            return cv2.adaptiveThreshold(
                processed, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
                cv2.THRESH_BINARY, 11, 2
            )
        except Exception as e:
            print(f"⚠️  Binarización adaptativa falló: {str(e)}")
            try:
                _, binary = cv2.threshold(image, 128, 255, cv2.THRESH_BINARY)
                return binary
            except:
                print("⚠️  Binarización simple también falló, devolviendo imagen original")
                return image