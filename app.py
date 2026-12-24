import os
import uuid
from pathlib import Path
from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.responses import FileResponse
from PIL import Image
import uvicorn

app = FastAPI(title="Document and Image Converter API", version="1.0.0")

UPLOAD_DIR = Path("uploads")
OUTPUT_DIR = Path("outputs")
UPLOAD_DIR.mkdir(exist_ok=True)
OUTPUT_DIR.mkdir(exist_ok=True)

ALLOWED_IMAGE = {"image/png", "image/jpeg", "image/jpg"}
ALLOWED_DOC = {"application/vnd.openxmlformats-officedocument.wordprocessingml.document"}


@app.get("/")
def root():
    return {"message": "Converter API is running", "docs": "/docs"}


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/convert/image")
async def convert_image(file: UploadFile = File(...), target_format: str = "jpeg"):
    if file.content_type not in ALLOWED_IMAGE:
        raise HTTPException(status_code=400, detail=f"Unsupported type: {file.content_type}. Allowed: PNG, JPEG")
    if target_format.lower() not in ("png", "jpeg", "jpg"):
        raise HTTPException(status_code=400, detail="target_format must be 'png' or 'jpeg'")

    file_id = str(uuid.uuid4())[:8]
    ext = Path(file.filename).suffix or ".bin"
    input_path = UPLOAD_DIR / f"{file_id}{ext}"
    input_path.write_bytes(await file.read())

    try:
        img = Image.open(input_path)
        if img.mode in ("RGBA", "LA", "P") and target_format.lower() in ("jpeg", "jpg"):
            img = img.convert("RGB")
        out_ext = ".jpg" if target_format.lower() in ("jpeg", "jpg") else ".png"
        output_path = OUTPUT_DIR / f"{file_id}{out_ext}"
        img.save(output_path, format="JPEG" if out_ext == ".jpg" else "PNG")
        return {
            "file_id": file_id,
            "original": file.filename,
            "converted": output_path.name,
            "download_url": f"/download/{output_path.name}",
            "format": "image/jpeg" if out_ext == ".jpg" else "image/png"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Conversion failed: {str(e)}")


@app.post("/convert/docx")
async def convert_docx(file: UploadFile = File(...)):
    if file.content_type not in ALLOWED_DOC:
        raise HTTPException(status_code=400, detail=f"Unsupported type: {file.content_type}. Only DOCX is supported")

    file_id = str(uuid.uuid4())[:8]
    input_path = UPLOAD_DIR / f"{file_id}.docx"
    output_path = OUTPUT_DIR / f"{file_id}.pdf"
    input_path.write_bytes(await file.read())

    try:
        from docx2pdf import convert
        convert(str(input_path), str(output_path))
    except ImportError:
        raise HTTPException(status_code=500, detail="docx2pdf not installed")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Conversion failed: {str(e)}")

    return {
        "file_id": file_id,
        "original": file.filename,
        "converted": output_path.name,
        "download_url": f"/download/{output_path.name}"
    }


@app.get("/download/{filename}")
def download_file(filename: str):
    file_path = OUTPUT_DIR / filename
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="File not found")
    return FileResponse(file_path, filename=filename)


@app.get("/list")
def list_files():
    uploads = [f.name for f in UPLOAD_DIR.iterdir()] if UPLOAD_DIR.exists() else []
    outputs = [f.name for f in OUTPUT_DIR.iterdir()] if OUTPUT_DIR.exists() else []
    return {"uploads": uploads, "outputs": outputs}


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)
