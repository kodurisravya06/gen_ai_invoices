import json
import logging
import time
import os
from pathlib import Path
from typing import Dict, Any, Optional
from PIL import Image
import google.generativeai as genai

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class VLMExtractor:
    def __init__(self, model_name='gemini-flash-latest'):
        self.model_name = model_name
        self.model = None
        api_key = os.getenv('GOOGLE_API_KEY')
        if not api_key:
            logger.warning('GOOGLE_API_KEY not set.')
            self.api_configured = False
        else:
            genai.configure(api_key=api_key)
            self.api_configured = True
        logger.info(f'Initializing VLMExtractor with model: {model_name}')
    
    def load_model(self):
        if self.model is not None:
            return
        if not self.api_configured:
            logger.error('Cannot load model: GOOGLE_API_KEY not configured')
            return
        logger.info(f'Loading model: {self.model_name}')
        try:
            self.model = genai.GenerativeModel(self.model_name)
            logger.info('Model loaded successfully')
        except Exception as e:
            logger.error(f'Error loading model: {e}')
            raise
    
    def extract_fields(self, image_path, doc_id=None):
        start_time = time.time()
        self.load_model()
        image_path = Path(image_path)
        if not image_path.exists():
            raise FileNotFoundError(f'Image not found: {image_path}')
        try:
            image = Image.open(image_path).convert('RGB')
            logger.info(f'Successfully loaded image: {image.size}')
        except Exception as e:
            logger.error(f'Error loading image: {e}')
            raise
        
        if not self.api_configured or self.model is None:
            logger.warning('API not configured - using fallback mock')
            fields = self._mock_extraction()
        else:
            fields = self._real_extraction(image)
        
        processing_time = time.time() - start_time
        result = {
            'doc_id': doc_id or image_path.stem,
            'fields': fields,
            'confidence': self._calculate_confidence(fields),
            'processing_time_sec': round(processing_time, 2),
            'cost_estimate_usd': round(processing_time * 0.001, 4)
        }
        return result
    
    def _real_extraction(self, image):
        # Concise prompt asking for JSON
        prompt = """Extract the following fields from this invoice image as JSON:
- dealer_name (string)
- model_name (string)
- horse_power (number)
- asset_cost (number)
- signature (object with present:bool, bbox:[x1,y1,x2,y2])
- stamp (object with present:bool, bbox:[x1,y1,x2,y2])
Return ONLY valid JSON. Use null if not found."""
        
        try:
            logger.info(f'Generating content with model: {self.model_name}')
            # Pass image first, then prompt - simpler list
            response = self.model.generate_content([prompt, image])
            logger.info('Received response')
            fields = self._parse_response(response.text)
            return fields
        except Exception as e:
            logger.error(f'Error during real extraction: {e}')
            return self._mock_extraction()
    
    def _mock_extraction(self):
        return {
            'dealer_name': None,
            'model_name': None,
            'horse_power': None,
            'asset_cost': None,
            'signature': {'present': False, 'bbox': None},
            'stamp': {'present': False, 'bbox': None}
        }
    
    def _parse_response(self, response):
        try:
            response = response.strip()
            # Remove markdown code blocks if present
            if '```json' in response:
                response = response.split('```json')[1].split('```')[0].strip()
            elif '```' in response:
                response = response.split('```')[1].strip()
            
            # Find JSON object
            start_idx = response.find('{')
            end_idx = response.rfind('}') + 1
            if start_idx != -1 and end_idx > start_idx:
                json_str = response[start_idx:end_idx]
                fields = json.loads(json_str)
                return fields
        except Exception as e:
            logger.warning(f'Failed to parse JSON: {e}')
        return self._mock_extraction()
    
    def _calculate_confidence(self, fields):
        total = 6
        filled = 0
        for k, v in fields.items():
            if v: filled += 1
        return round(filled / total, 2)

    def batch_extract(self, image_paths, output_dir=None):
        results = []
        for p in image_paths:
            try:
                r = self.extract_fields(p)
                results.append(r)
                if output_dir:
                    out = Path(output_dir) / f"{r['doc_id']}.json"
                    out.parent.mkdir(parents=True, exist_ok=True)
                    with open(out, 'w', encoding='utf-8') as f:
                        json.dump(r, f, indent=2)
            except Exception as e:
                logger.error(f'Failed {p}: {e}')
        return results
