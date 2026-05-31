import os
import tempfile
import time
from pathlib import Path

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from markitdown import MarkItDown


ROOT_DIR = Path(__file__).resolve().parent
PUBLIC_DIR = ROOT_DIR / "public"
MAX_UPLOAD_BYTES = 10 * 1024 * 1024
ALLOWED_EXTENSIONS = {
    ".csv",
    ".docx",
    ".epub",
    ".html",
    ".htm",
    ".xls",
    ".json",
    ".md",
    ".pdf",
    ".pptx",
    ".txt",
    ".xlsx",
    ".xml",
    ".zip",
}

app = FastAPI(title="MarkItDown Web", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)

if PUBLIC_DIR.exists():
    app.mount("/assets", StaticFiles(directory=PUBLIC_DIR), name="assets")


@app.get("/", include_in_schema=False)
async def index():
    return FileResponse(PUBLIC_DIR / "index.html")


@app.get("/api/health")
async def health():
    return {"ok": True}


@app.post("/api/convert")
async def convert(file: UploadFile = File(...)):
    filename = Path(file.filename or "upload").name
    suffix = Path(filename).suffix.lower()

    if suffix not in ALLOWED_EXTENSIONS:
        allowed = ", ".join(sorted(ALLOWED_EXTENSIONS))
        raise HTTPException(
            status_code=415,
            detail=f"Unsupported file type. Allowed extensions: {allowed}",
        )

    started = time.perf_counter()
    total_bytes = 0

    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as temp_file:
            temp_path = Path(temp_file.name)

            while True:
                chunk = await file.read(1024 * 1024)
                if not chunk:
                    break

                total_bytes += len(chunk)
                if total_bytes > MAX_UPLOAD_BYTES:
                    raise HTTPException(
                        status_code=413,
                        detail="File is too large. Uploads are limited to 10 MB.",
                    )

                temp_file.write(chunk)

        converter = MarkItDown(enable_plugins=False)
        result = converter.convert_local(str(temp_path))
        markdown = getattr(result, "text_content", None) or getattr(result, "markdown", "")

        return JSONResponse(
            {
                "filename": filename,
                "bytes": total_bytes,
                "markdown": markdown,
                "elapsedMs": round((time.perf_counter() - started) * 1000),
            }
        )
    except HTTPException:
        raise
    except Exception as exc:
        print(f"Conversion failed for {filename}: {exc}")
        raise HTTPException(
            status_code=500,
            detail="Conversion failed for this file. Try a smaller or simpler document.",
        ) from exc
    finally:
        await file.close()
        if "temp_path" in locals() and temp_path.exists():
            os.unlink(temp_path)
