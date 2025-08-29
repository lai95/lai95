import os
from datetime import datetime
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
from reportlab.lib.units import mm

from .models import ReportData
from .storage import REPORTS_DIR
from .branding import REPORT_TITLE, COMPANY_NAME, FOOTER_TEXT


def generate_pdf_report(report: ReportData) -> str:
	os.makedirs(REPORTS_DIR, exist_ok=True)
	filename = f"SRG_{report.serial_number or 'NA'}_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.pdf"
	path = os.path.join(REPORTS_DIR, filename)
	c = canvas.Canvas(path, pagesize=A4)
	width, height = A4

	# Header
	c.setFont("Helvetica-Bold", 18)
	c.drawString(20 * mm, height - 20 * mm, REPORT_TITLE)
	c.setFont("Helvetica", 10)
	c.drawRightString(width - 20 * mm, height - 18 * mm, COMPANY_NAME)

	# Body fields
	y = height - 35 * mm
	c.setFont("Helvetica", 12)
	fields = [
		("Equipment Type", report.equipment_type),
		("Serial Number", report.serial_number),
		("WH Code", report.wh_code),
		("Notes", report.notes),
	]
	for label, value in fields:
		c.drawString(20 * mm, y, f"{label}: {value}")
		y -= 8 * mm

	# Images (fit a few per page)
	y -= 5 * mm
	max_w = width - 40 * mm
	max_h = 50 * mm
	for idx, img_path in enumerate(report.image_paths[:4]):
		try:
			c.drawImage(ImageReader(img_path), 20 * mm, y - max_h, width=max_w, height=max_h, preserveAspectRatio=True, anchor='n')
			y -= max_h + 5 * mm
			if y < 40 * mm:
				c.showPage()
				y = height - 25 * mm
		except Exception:
			continue

	# Footer
	c.setFont("Helvetica-Oblique", 9)
	c.drawString(20 * mm, 15 * mm, FOOTER_TEXT)
	c.drawRightString(width - 20 * mm, 15 * mm, datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC"))

	c.save()
	return path
