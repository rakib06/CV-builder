# CV Builder (Python/Flask)

A web app to edit your resume once and export multiple versions (US, Canada, Germany, Malaysia, Education) as **PDF** and **DOCX**. 
It includes section toggles (hide/show skills/projects) and per-version edits.

## Quickstart

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# Mac/Linux may need these for WeasyPrint:
#   brew install pango cairo gdk-pixbuf libffi  # macOS (Homebrew)
#   sudo apt-get install -y libpango-1.0-0 libcairo2 libgdk-pixbuf2.0-0 libffi-dev  # Debian/Ubuntu

FLASK_APP=app.py flask run  # then open http://127.0.0.1:5000
```

## Export
- **PDF** uses WeasyPrint to render from HTML (ensures pixel-perfect preview-to-PDF parity).
- **DOCX** uses `python-docx` (programmatic composition) for ATS-friendly editable Word files.

## Deploy
- **Render/Railway/DigitalOcean**: add a web service with `python app.py`.
- **Docker**: use the included `Dockerfile` (install system deps for WeasyPrint).

## Structure
```
app.py
templates/
  base.html
  editor.html
  preview.html
  variants/
    us.html
    canada.html
    germany.html
    malaysia.html
    education.html
static/
  app.js
  app.css
sample_data.json
Dockerfile
Procfile
requirements.txt
```

---
