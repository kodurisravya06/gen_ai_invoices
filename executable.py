#!/usr/bin/env python3
import argparse
import json
import logging
import sys
import os
import time
from pathlib import Path
from PIL import Image
import google.generativeai as genai

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def parse_arguments():
    parser = argparse.ArgumentParser(description='Extract invoice fields')
    parser.add_argument('--input', type=str, required=True, help='Input image')
    parser.add_argument('--output', type=str, required=True, help='Output JSON')
    return parser.parse_args()

def extract_fields(image_path, api_key):
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel('gemini-flash-latest')
    
    prompt = """Extract these fields as JSON:
- dealer_name (string)
- model_name (string)
- horse_power (number)
- asset_cost (number)
- signature (object with present:bool, bbox:[x1,y1,x2,y2])
- stamp (object with present:bool, bbox:[x1,y1,x2,y2])
Return ONLY valid JSON. Use null if not found."""

    try:
        image = Image.open(image_path).convert('RGB')
        response = model.generate_content([prompt, image])
        text = response.text
        # Cleanup json
        if '```json' in text:
            text = text.split('```json')[1].split('```')[0].strip()
        elif '```' in text:
            text = text.split('```')[1].strip()
        return json.loads(text)
    except Exception as e:
        logger.error(f"Extraction failed: {e}")
        return None

def main():
    args = parse_arguments()
    api_key = os.getenv('GOOGLE_API_KEY')
    if not api_key:
        logger.error("GOOGLE_API_KEY not set")
        sys.exit(1)
        
    input_path = Path(args.input)
    output_path = Path(args.output)
    
    logger.info(f"Processing: {input_path}")
    start = time.time()
    
    fields = extract_fields(input_path, api_key)
    
    if fields:
        # Calculate confidence (percentage of non-null fields)
        total_fields = 6
        filled_fields = 0
        for key, value in fields.items():
            if value is not None and value != "":
                if isinstance(value, dict) and "present" in value:
                    if value["present"]: filled_fields += 1
                else:
                    filled_fields += 1
        
        confidence = round(filled_fields / total_fields, 2)
        processing_time_sec = round(time.time() - start, 2)
        # Heuristic for cost estimate (based on Gemini Flash pricing approx)
        cost_estimate_usd = round(processing_time_sec * 0.0005, 4)
        
        result = {
            "doc_id": input_path.stem,
            "fields": fields,
            "confidence": confidence,
            "processing_time_sec": processing_time_sec,
            "cost_estimate_usd": cost_estimate_usd
        }
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(result, f, indent=2)
        logger.info(f"Saved to {output_path}")
    else:
        logger.error("Failed to extract fields")
        sys.exit(1)

if __name__ == "__main__":
    main()
