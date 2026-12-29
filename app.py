import os
import io
import uuid
from datetime import date

from flask import (
    Flask, render_template, request, redirect,
    url_for, flash, send_file, abort
)

import qrcode
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import simpleSplit, ImageReader

from database import (
    initialize_database,
    add_certificate,
    get_all_certificates,
    get_certificate
)

app = Flask(__name__)
app.secret_key = os.environ.get(
    "SECRET_KEY", "change-this-demo-secret"
)

initialize_database()


@app.route("/")
def home():
    certificates = get_all_certificates()

    return render_template(
        "index.html",
        certificates=certificates,
        total=len(certificates)
    )


@app.route("/generate", methods=["GET", "POST"])
def generate():
    if request.method == "POST":
        student_name = request.form.get(
            "student_name", ""
        ).strip()

        course = request.form.get(
            "course", ""
        ).strip()

        department = request.form.get(
            "department", ""
        ).strip()

        description = request.form.get(
            "description", ""
        ).strip()

        if not student_name or not course:
            flash("Student name and course are required.", "error")
            return redirect(url_for("generate"))

        certificate_id = "CV-" + uuid.uuid4().hex[:10].upper()
        issue_date = date.today().strftime("%d %B %Y")

        add_certificate(
            certificate_id,
            student_name,
            course,
            department,
            description,
            issue_date
        )

        flash("Sample certificate generated successfully.", "success")

        return redirect(
            url_for("download_pdf", certificate_id=certificate_id)
        )

    return render_template("generate.html")


@app.route("/records")
def records():
    certificates = get_all_certificates()
    return render_template(
        "records.html",
        certificates=certificates
    )


@app.route("/verify", methods=["GET", "POST"])
def verify():
    certificate = None
    searched = False

    if request.method == "POST":
        searched = True
        certificate_id = request.form.get(
            "certificate_id", ""
        ).strip()

        if certificate_id:
            certificate = get_certificate(certificate_id)

    return render_template(
        "verify.html",
        certificate=certificate,
        searched=searched
    )


@app.route("/verify/<certificate_id>")
def verify_link(certificate_id):
    certificate = get_certificate(certificate_id)

    return render_template(
        "verify.html",
        certificate=certificate,
        searched=True
    )


@app.route("/download/<certificate_id>")
def download_pdf(certificate_id):
    certificate = get_certificate(certificate_id)

    if certificate is None:
        abort(404)

    buffer = io.BytesIO()
    page_width, page_height = landscape(A4)

    pdf = canvas.Canvas(
        buffer,
        pagesize=landscape(A4)
    )

    # Certificate background
    pdf.setFillColor(HexColor("#FFFEFA"))
    pdf.rect(
        0, 0, page_width, page_height,
        fill=1, stroke=0
    )

    # Outer and inner gold borders
    pdf.setStrokeColor(HexColor("#B38A3E"))
    pdf.setLineWidth(4)
    pdf.rect(
        22, 22, page_width - 44, page_height - 44
    )

    pdf.setLineWidth(1)
    pdf.rect(
        32, 32, page_width - 64, page_height - 64
    )

    # Decorative corner details
    pdf.setStrokeColor(HexColor("#C9A45C"))
    pdf.setLineWidth(1.5)

    for x in (45, page_width - 45):
        for y in (45, page_height - 45):
            pdf.circle(x, y, 7, stroke=1, fill=0)

    # Demo watermark
    pdf.saveState()
    pdf.translate(page_width / 2, page_height / 2)
    pdf.rotate(25)
    pdf.setFillColor(HexColor("#E9E2D4"))
    pdf.setFont("Helvetica-Bold", 30)
    pdf.drawCentredString(
        0, 0, "SAMPLE - DEMO PROJECT"
    )
    pdf.restoreState()

    # Small top label
    pdf.setFillColor(HexColor("#A17A2D"))
    pdf.setFont("Helvetica-Bold", 10)
    pdf.drawCentredString(
        page_width / 2,
        page_height - 63,
        "CERTIVERIFY"
    )

    # Main certificate heading
    pdf.setFillColor(HexColor("#203653"))
    pdf.setFont("Helvetica-Bold", 25)
    pdf.drawCentredString(
        page_width / 2,
        page_height - 103,
        "CERTIFICATE OF ACHIEVEMENT"
    )

    pdf.setStrokeColor(HexColor("#B38A3E"))
    pdf.setLineWidth(1)
    pdf.line(
        page_width / 2 - 120, page_height - 118,
        page_width / 2 + 120, page_height - 118
    )

    pdf.setFillColor(HexColor("#555555"))
    pdf.setFont("Helvetica", 13)
    pdf.drawCentredString(
        page_width / 2,
        page_height - 153,
        "This certificate is presented to"
    )

    # Student name
    name = certificate["student_name"]
    name_font = 29

    while (
        pdf.stringWidth(name, "Helvetica-Bold", name_font)
        > page_width - 140 and name_font > 16
    ):
        name_font -= 1

    pdf.setFillColor(HexColor("#203653"))
    pdf.setFont("Helvetica-Bold", name_font)
    pdf.drawCentredString(
        page_width / 2,
        page_height - 198,
        name
    )

    pdf.setStrokeColor(HexColor("#B38A3E"))
    pdf.line(
        150, page_height - 211,
        page_width - 150, page_height - 211
    )

    pdf.setFillColor(HexColor("#555555"))
    pdf.setFont("Helvetica", 12)
    pdf.drawCentredString(
        page_width / 2,
        page_height - 245,
        "for successfully completing"
    )

    # Course title
    course = certificate["course"]
    course_font = 21

    while (
        pdf.stringWidth(course, "Helvetica-Bold", course_font)
        > page_width - 150 and course_font > 13
    ):
        course_font -= 1

    pdf.setFillColor(HexColor("#A17A2D"))
    pdf.setFont("Helvetica-Bold", course_font)
    pdf.drawCentredString(
        page_width / 2,
        page_height - 280,
        course
    )

    # Department
    pdf.setFillColor(HexColor("#444444"))
    pdf.setFont("Helvetica", 11)
    pdf.drawCentredString(
        page_width / 2,
        page_height - 308,
        "Department: " + (certificate["department"] or "Not specified")
    )

    # Description
    description = certificate["description"] or (
        "This certificate recognizes successful completion."
    )

    description_lines = simpleSplit(
        description,
        "Helvetica",
        10,
        page_width - 180
    )

    pdf.setFont("Helvetica", 10)
    y = page_height - 335

    for line in description_lines[:2]:
        pdf.drawCentredString(page_width / 2, y, line)
        y -= 15

    # Date and unique ID
    pdf.setFillColor(HexColor("#333333"))
    pdf.setFont("Helvetica", 9)

    pdf.drawString(
        65, 82,
        "Issue Date: " + certificate["issue_date"]
    )

    pdf.drawString(
        65, 64,
        "Certificate ID: " + certificate["certificate_id"]
    )

    # QR code with public verification URL
    public_base = os.environ.get("PUBLIC_BASE_URL", "").rstrip("/")

    if public_base:
        verify_url = (
            public_base + url_for(
                "verify_link",
                certificate_id=certificate_id
            )
        )
    else:
        verify_url = url_for(
            "verify_link",
            certificate_id=certificate_id,
            _external=True
        )

    qr = qrcode.make(verify_url)
    qr_buffer = io.BytesIO()
    qr.save(qr_buffer, format="PNG")
    qr_buffer.seek(0)

    pdf.drawImage(
        ImageReader(qr_buffer),
        page_width - 125,
        48,
        width=68,
        height=68
    )

    # Signature placeholder
    pdf.setStrokeColor(HexColor("#555555"))
    pdf.line(
        page_width - 300, 91,
        page_width - 155, 91
    )

    pdf.setFillColor(HexColor("#333333"))
    pdf.setFont("Helvetica", 9)
    pdf.drawCentredString(
        page_width - 227,
        75,
        "Authorized Signatory"
    )

    pdf.save()
    buffer.seek(0)

    return send_file(
        buffer,
        mimetype="application/pdf",
        as_attachment=True,
        download_name=certificate_id + ".pdf"
    )


@app.errorhandler(404)
def not_found(error):
    return "The requested certificate or page was not found.", 404


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 5000)),
        debug=False
    )