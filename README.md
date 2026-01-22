# GenAI Invoices — IDFC FIRST Bank Quotation Extraction

This repository contains a Document AI pipeline to extract structured fields from semi-structured tractor quotation invoices.

## 🧠 Problem
Convert quotation PDFs into structured JSON format by automatically extracting:
- Dealer name
- Model name
- Horse power
- Asset cost
- Signature and stamp (presence + bounding boxes)

## 🚀 Solution Overview
We follow an OCR + rule-based extraction pipeline:

1. **PDF to Image Conversion**
   - Convert document pages to image format.

2. **OCR Text Extraction**
   - Use PaddleOCR for extracting text from quotation images.

3. **Rule-based Field Extraction**
   - Dealer name and model name extracted using text matching.
   - Horse power is null if not explicitly present.
   - Asset cost extracted using numeric pattern matching.

4. **Object Detection for Signature & Stamp**
   - Use a lightweight YOLO based model to detect signatures and stamps.
   - Return bounding box coordinates for both.

5. **JSON Output Format**
   - Return a single JSON object with all fields and confidence scores.

## 🧾 Output JSON Specification
```json
{
  "doc_id": "<document_id>",
  "fields": {
    "dealer_name": "<string | null>",
    "model_name": "<string | null>",
    "horse_power": {
      "value": null,
      "reason": "Not present",
      "confidence": 0.0
    },
    "asset_cost": <number | null>,
    "signature": {
      "present": <true | false>,
      "bbox": [x1, y1, x2, y2]
    },
    "stamp": {
      "present": <true | false>,
      "bbox": [x1, y1, x2, y2]
    }
  },
  "confidence": <float>,
  "processing_time_sec": <float>,
  "cost_estimate_usd": <float>
}
