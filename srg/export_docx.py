import os
from datetime import datetime
from docx import Document
from docx.shared import Inches

from .models import ReportData
from .storage import REPORTS_DIR
from .branding import REPORT_TITLE, COMPANY_NAME


def generate_docx_report(report: ReportData) -> str:
	os.makedirs(REPORTS_DIR, exist_ok=True)
	filename = f"SRG_{report.serial_number or 'NA'}_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.docx"
	path = os.path.join(REPORTS_DIR, filename)

	doc = Document()
	doc.add_heading(REPORT_TITLE, level=1)
	doc.add_paragraph(COMPANY_NAME)

	table = doc.add_table(rows=0, cols=2)
	for label, value in [
		("Equipment Type", report.equipment_type),
		("Serial Number", report.serial_number),
		("WH Code", report.wh_code),
		("Notes", report.notes),
	]:
		row_cells = table.add_row().cells
		row_cells[0].text = label
		row_cells[1].text = value

	doc.add_paragraph("Images:")
	for img_path in report.image_paths[:8]:
		try:
			doc.add_picture(img_path, width=Inches(5.5))
		except Exception:
			continue

	doc.save(path)
	return path
