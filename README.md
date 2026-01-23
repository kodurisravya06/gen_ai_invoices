# GenAI Invoice Extraction – IDFC FIRST Bank

This project extracts structured information from semi-structured tractor quotation PDFs for banking automation.

## Problem
Quotation PDFs received by banks require manual verification, which is slow and error-prone.

## Approach
PDF → Image → OCR → Rule-based Extraction → Object Detection → JSON Output

## Key Design Decisions
- Horse power is returned as null if not explicitly mentioned in the document to avoid hallucination.
- Signature and stamp are detected using object detection with bounding box coordinates.
- Output includes confidence score, processing time, and cost estimate.

## Output
See {
  "doc_id": "172448470_3_pg15",
  "fields": {
    "dealer_name": "THE ORISSA AGRO INDUSTRIES CORPORATION LTD.",
    "model_name": "Kubota MU 5502 4WD",
    "horse_power": null,
    "asset_cost": 1106506,
    "signature": {
      "present": true,
      "bbox": [
        771,
        866,
        929,
        937
      ]
    },
    "stamp": {
      "present": true,
      "bbox": [
        767,
        930,
        959,
        977
      ]
    }
  },
  "confidence": 0.83,
  "processing_time_sec": 13.32,
  "cost_estimate_usd": 0.0067
}[test_result.json](https://github.com/user-attachments/files/24811297/test_result.json)
`` for the final structured output format.
