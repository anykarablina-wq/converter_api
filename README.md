# Document and Image Converter API

REST API service on FastAPI: converts images (PNG <-> JPEG) and documents (DOCX -> PDF).

## Installation

1. Install dependencies:
   pip install -r requirements.txt
2. Create test files:
   python create_tests.py

## Run

   python app.py

Open Swagger UI: http://127.0.0.1:8000/docs

## API Operations

| Method | Path | Description |
|--------|------|-------------|
| GET | /health | Health check |
| POST | /convert/image?target_format=jpeg | Convert PNG to JPEG (or back) |
| POST | /convert/docx | Convert DOCX to PDF |
| GET | /download/{filename} | Download converted file |
| GET | /list | List files in uploads/ and outputs/ |

## Example: PNG to JPEG

Request: POST /convert/image (multipart: file=test_image.png, target_format=jpeg)

Response 200:
{
  "file_id": "b36e2830",
  "original": "test_image.png",
  "converted": "b36e2830.jpg",
  "download_url": "/download/b36e2830.jpg",
  "format": "image/jpeg"
}

## Error handling

Uploading an unsupported file returns 400:
{
  "detail": "Unsupported type: text/plain. Allowed: PNG, JPEG"
}
