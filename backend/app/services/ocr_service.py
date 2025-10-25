import easyocr
import cv2
import numpy as np
from PIL import Image
import io
import base64
from typing import Dict, List, Any, Tuple
import re

class OCRService:
    def __init__(self):
        self.reader = easyocr.Reader(['en'], gpu=False)
        
    def preprocess_image(self, image: np.ndarray) -> np.ndarray:
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        denoised = cv2.fastNlMeansDenoising(gray)
        _, binary = cv2.threshold(denoised, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        kernel = np.ones((1, 1), np.uint8)
        morph = cv2.morphologyEx(binary, cv2.MORPH_CLOSE, kernel)
        return morph
    
    def decode_base64_image(self, base64_string: str) -> np.ndarray:
        if ',' in base64_string:
            base64_string = base64_string.split(',')[1]
        image_bytes = base64.b64decode(base64_string)
        image = Image.open(io.BytesIO(image_bytes))
        return cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)
    
    def extract_numbers(self, text: str) -> List[float]:
        pattern = r'[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?'
        matches = re.findall(pattern, text)
        return [float(m) for m in matches]
    
    def extract_trading_data(self, ocr_results: List[Tuple]) -> Dict[str, Any]:
        all_text = ' '.join([result[1] for result in ocr_results])
        numbers = self.extract_numbers(all_text)
        
        extracted_data = {
            'prices': [],
            'volumes': [],
            'deltas': [],
            'timestamps': [],
            'raw_text': all_text
        }
        
        for result in ocr_results:
            bbox, text, confidence = result
            text_lower = text.lower()
            
            if any(keyword in text_lower for keyword in ['price', 'bid', 'ask', 'last']):
                nums = self.extract_numbers(text)
                if nums:
                    extracted_data['prices'].extend(nums)
            
            if any(keyword in text_lower for keyword in ['vol', 'volume', 'qty', 'size']):
                nums = self.extract_numbers(text)
                if nums:
                    extracted_data['volumes'].extend(nums)
            
            if any(keyword in text_lower for keyword in ['delta', 'diff', 'change']):
                nums = self.extract_numbers(text)
                if nums:
                    extracted_data['deltas'].extend(nums)
        
        return extracted_data
    
    async def process_image(self, base64_image: str) -> Dict[str, Any]:
        image = self.decode_base64_image(base64_image)
        preprocessed = self.preprocess_image(image)
        results = self.reader.readtext(preprocessed)
        
        bounding_boxes = []
        full_text = []
        total_confidence = 0
        
        for bbox, text, confidence in results:
            bounding_boxes.append({
                'bbox': bbox,
                'text': text,
                'confidence': confidence
            })
            full_text.append(text)
            total_confidence += confidence
        
        avg_confidence = total_confidence / len(results) if results else 0
        extracted_data = self.extract_trading_data(results)
        
        return {
            'text': ' '.join(full_text),
            'confidence': avg_confidence,
            'bounding_boxes': bounding_boxes,
            'extracted_data': extracted_data
        }

ocr_service = OCRService()
