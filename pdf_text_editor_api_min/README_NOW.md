# PDF Text Editor API (Minimal)

## Deploy on Render
1) Push these files to a GitHub repo.
2) In Render: New → Web Service → connect repo.
3) Build Command: `pip install -r requirements.txt`
4) Start Command: `uvicorn app:app --host 0.0.0.0 --port 8000`

## Test (replace BASE with your Render URL)
```bash
BASE="https://your-app.onrender.com"

curl "$BASE/healthz"
curl -F file=@"/FULL/PATH/TO/sample.pdf" "$BASE/upload"
curl -X POST -H "Content-Type: application/json"   -d '{"file_id":"REPLACE","find":"ABC Pvt Ltd","replace":"ZenNova Inc"}'   "$BASE/edit_replace"
curl -L "$BASE/download?revision_id=REPLACE" -o out.pdf
```

## Connect to a Custom GPT (Actions)
- Import `openapi.yaml`
- Server URL = your Render URL
- Endpoints: POST /upload, POST /edit_replace, GET /download
