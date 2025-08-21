from flask import Flask, render_template, request, redirect, url_for, send_file, jsonify
from weasyprint import HTML
from io import BytesIO
from datetime import datetime
import json
from docx import Document
from docx.shared import Pt, Inches

app = Flask(__name__)
app.config["JSON_SORT_KEYS"] = False

# In-memory store for demo; replace with DB for prod
STATE = {
    "data": None,
    "variant": "US"
}

VARIANTS = ["US", "Canada", "Germany", "Malaysia", "Education"]

def load_default():
    global STATE
    if STATE["data"] is None:
        with open("sample_data.json", "r", encoding="utf-8") as f:
            STATE["data"] = json.load(f)

def apply_overrides(data, variant):
    d = json.loads(json.dumps(data))  # deep copy
    overrides = (d.get("variant_overrides") or {}).get(variant, {})
    # simple deep merge
    def merge(a, b):
        for k, v in b.items():
            if isinstance(v, dict) and isinstance(a.get(k), dict):
                merge(a[k], v)
            else:
                a[k] = v
        return a
    return merge(d, overrides)

def ym_to_text(ym):
    if not ym:
        return ""
    if ym.lower() == "present":
        return "Present"
    y, m = ym.split("-")
    dt = datetime(int(y), int(m), 1)
    return dt.strftime("%b %Y")

@app.route("/", methods=["GET"])
def editor():
    load_default()
    return render_template("editor.html", data=STATE["data"], variants=VARIANTS, active=STATE["variant"])

@app.post("/save")
def save():
    payload = request.get_json(force=True)
    STATE["data"] = payload.get("data", STATE["data"])
    STATE["variant"] = payload.get("variant", STATE["variant"])
    return jsonify({"ok": True})

@app.get("/preview")
def preview():
    load_default()
    variant = request.args.get("variant", STATE["variant"])
    STATE["variant"] = variant
    data = apply_overrides(STATE["data"], variant)
    return render_template("preview.html", data=data, variant=variant, ym_to_text=ym_to_text)

@app.get("/toggle")
def toggle():
    """Toggle sections via HTMX (skills/projects)."""
    section = request.args.get("section")
    load_default()
    STATE["data"]["show"][section] = not STATE["data"]["show"].get(section, True)
    return jsonify({"ok": True, "show": STATE["data"]["show"]})

@app.get("/export/pdf")
def export_pdf():
    load_default()
    variant = request.args.get("variant", STATE["variant"])
    data = apply_overrides(STATE["data"], variant)
    html = render_template("preview.html", data=data, variant=variant, ym_to_text=ym_to_text)
    pdf = HTML(string=html, base_url=request.host_url).write_pdf()
    return send_file(BytesIO(pdf), mimetype="application/pdf", as_attachment=True, download_name=f"{variant}_resume.pdf")

@app.get("/export/docx")
def export_docx():
    load_default()
    variant = request.args.get("variant", STATE["variant"])
    data = apply_overrides(STATE["data"], variant)

    doc = Document()
    styles = doc.styles
    # Title
    title = doc.add_heading(level=0)
    run = title.add_run(data["basics"]["name"])
    run.font.size = Pt(18)
    run.bold = True
    doc.add_paragraph(f'{data["basics"].get("label","")}')

    contact = []
    b = data["basics"]
    if b.get("email"): contact.append(b["email"])
    if b.get("phone"): contact.append(b["phone"])
    loc = b.get("location",{})
    if loc.get("city"): contact.append(f'{loc.get("city")}, {loc.get("country","")}')
    doc.add_paragraph(" | ".join(contact))

    # Summary
    doc.add_heading("Summary", level=1)
    doc.add_paragraph(b.get("summary",""))

    # Experience
    doc.add_heading("Experience", level=1)
    for w in data.get("work", []):
        p = doc.add_paragraph()
        p.add_run(f'{w.get("position","")} — {w.get("company","")}').bold = True
        p.add_run(f'  ({ym_to_text(w.get("startDate",""))} – {ym_to_text(w.get("endDate",""))})')
        for h in w.get("highlights", []):
            doc.add_paragraph(h, style="List Bullet")

    # Education
    doc.add_heading("Education", level=1)
    for e in data.get("education", []):
        p = doc.add_paragraph()
        p.add_run(f'{e.get("institution","")}').bold = True
        p.add_run(f' — {e.get("studyType","")}, {e.get("area","")} ({e.get("score","")})')
        p.add_run(f'  [{ym_to_text(e.get("startDate",""))} – {ym_to_text(e.get("endDate",""))}]')

    # Skills
    if data.get("show", {}).get("skills", True):
        doc.add_heading("Skills", level=1)
        doc.add_paragraph(", ".join(data.get("skills", [])))

    # Projects
    if data.get("show", {}).get("projects", True):
        doc.add_heading("Projects", level=1)
        for pr in data.get("projects", []):
            p = doc.add_paragraph()
            p.add_run(pr.get("name","")).bold = True
            if pr.get("summary"):
                doc.add_paragraph(pr["summary"], style=None)

    bio = BytesIO()
    doc.save(bio)
    bio.seek(0)
    return send_file(bio, mimetype="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                     as_attachment=True, download_name=f"{variant}_resume.docx")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
