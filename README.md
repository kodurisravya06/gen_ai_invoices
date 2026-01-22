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
See `examples/output.json` for the final structured output format.
