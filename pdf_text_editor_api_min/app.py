# app.py — simple PDF text replace API (single file)
# Deploy on Render:
#   Build Command: pip install -r requirements.txt
#   Start Command: uvicorn app:app --host 0.0.0.0 --port 8000

import io, uuid
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import StreamingResponse
import fitz  # PyMuPDF

app = FastAPI(title="PDF Text Editor API", version="1.0")

STORE = {}  # {file_id: bytes or revision_id: bytes}

@app.get("/healthz")
def healthz():
    return {"status": "ok"}

@app.post("/upload")
async def upload(file: UploadFile = File(...)):
    if file.content_type != "application/pdf":
        raise HTTPException(status_code=400, detail="Only PDF allowed")
    data = await file.read()
    fid = f"f_{uuid.uuid4().hex}"
    STORE[fid] = data
    return {"file_id": fid}

@app.post("/edit_replace")
async def edit_replace(payload: dict):
    """JSON body:
    {
      "file_id": "f_...",
      "find": "ABC Pvt Ltd",
      "replace": "ZenNova Inc",
      "page": 2   # optional (1-based). If missing, replace on all pages.
    }
    """
    fid = payload.get("file_id")
    find_text = payload.get("find")
    replace_text = payload.get("replace")
    page_target = payload.get("page")
    if not fid or not find_text or replace_text is None:
        raise HTTPException(status_code=400, detail="Need file_id, find, replace")
    if fid not in STORE:
        raise HTTPException(status_code=404, detail="File not found")

    doc = fitz.open(stream=STORE[fid], filetype="pdf")
    replaced = 0

    def replace_on_page(pg, needle, repl):
        nonlocal replaced
        for rect in pg.search_for(needle):
            # white background, then write replacement text
            pg.draw_rect(rect, color=(1,1,1), fill=(1,1,1))
            pg.insert_textbox(rect, repl, fontsize=10)
            replaced += 1

    if page_target:
        idx = page_target - 1
        if idx < 0 or idx >= doc.page_count:
            raise HTTPException(status_code=400, detail="invalid page")
        replace_on_page(doc.load_page(idx), find_text, replace_text)
    else:
        for pno in range(doc.page_count):
            replace_on_page(doc.load_page(pno), find_text, replace_text)

    import io
    out = io.BytesIO()
    doc.save(out)
    rid = f"r_{uuid.uuid4().hex}"
    STORE[rid] = out.getvalue()
    return {"revision_id": rid, "replaced": replaced}

@app.get("/download")
def download(revision_id: str):
    data = STORE.get(revision_id)
    if not data:
        raise HTTPException(status_code=404, detail="Not found")
    return StreamingResponse(io.BytesIO(data), media_type="application/pdf")
