import os
from typing import List

import streamlit as st
from PIL import Image

# Add project root to sys.path for reliable imports when run via `streamlit run app/main.py`
import sys
from pathlib import Path
_PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(_PROJECT_ROOT) not in sys.path:
	sys.path.insert(0, str(_PROJECT_ROOT))

from srg.models import ReportData
from srg.storage import ensure_runtime_dirs, save_uploaded_images
from srg.telemetry import parse_simple_kv_log, apply_telemetry_to_defaults
from srg.export_pdf import generate_pdf_report
from srg.export_docx import generate_docx_report
from srg.branding import APP_TITLE, COMPANY_NAME


ensure_runtime_dirs()

st.set_page_config(page_title=APP_TITLE, layout="wide")
st.title(APP_TITLE)
st.caption(f"{COMPANY_NAME} • MVP")

st.sidebar.header("Telemetry (PXE) - MVP Stub")
telemetry_file = st.sidebar.file_uploader("Upload telemetry log (key=value lines)", type=["txt", "log"])

if "defaults" not in st.session_state:
	st.session_state.defaults = {
		"equipment_type": "Server",
		"serial_number": "",
		"wh_code": "",
		"notes": "",
	}

if telemetry_file is not None:
	content = telemetry_file.read().decode("utf-8", errors="ignore")
	telemetry = parse_simple_kv_log(content)
	st.sidebar.success("Telemetry parsed. Fields prefilled where available.")
	st.session_state.defaults = apply_telemetry_to_defaults(st.session_state.defaults, telemetry)

st.markdown("---")

st.subheader("Report Details")

with st.form("report_form", clear_on_submit=False):
	equipment_type = st.selectbox(
		"Equipment Type",
		["Server", "Antenna", "Switch", "Router", "Other"],
		index=["Server", "Antenna", "Switch", "Router", "Other"].index(st.session_state.defaults.get("equipment_type", "Server")),
	)
	serial_number = st.text_input("Serial Number", value=st.session_state.defaults.get("serial_number", ""))
	wh_code = st.text_input("WH Code", value=st.session_state.defaults.get("wh_code", ""))
	notes = st.text_area("Notes", value=st.session_state.defaults.get("notes", ""), height=120)

	uploaded_images = st.file_uploader(
		"Upload Images (before/after)",
		accept_multiple_files=True,
		type=["png", "jpg", "jpeg"],
	)

	submitted = st.form_submit_button("Save inputs (not generating yet)")
	if submitted:
		st.success("Inputs saved in session.")

st.session_state.defaults.update(
	{
		"equipment_type": equipment_type,
		"serial_number": serial_number,
		"wh_code": wh_code,
		"notes": notes,
	}
)

st.subheader("Preview")
col1, col2 = st.columns([2, 1])
with col1:
	st.write("Basic field preview:")
	st.json(
		{
			"equipment_type": equipment_type,
			"serial_number": serial_number,
			"wh_code": wh_code,
			"notes": notes,
		}
	)
with col2:
	st.write("Images preview (first 3):")
	if uploaded_images:
		for file in uploaded_images[:3]:
			try:
				img = Image.open(file)
				st.image(img, caption=file.name, use_column_width=True)
			except Exception:
				st.warning(f"Could not preview {file.name}")
	else:
		st.info("No images uploaded")

st.markdown("---")
st.subheader("Generate Report")

left, right = st.columns(2)


def build_report_data(persisted_image_paths: List[str]) -> ReportData:
	return ReportData(
		equipment_type=equipment_type,
		serial_number=serial_number,
		wh_code=wh_code,
		notes=notes,
		image_paths=persisted_image_paths,
	)

with left:
	if st.button("Generate PDF"):
		persisted = save_uploaded_images(uploaded_images or [])
		report_data = build_report_data(persisted)
		output_path = generate_pdf_report(report_data)
		st.success(f"PDF generated: {os.path.basename(output_path)}")
		with open(output_path, "rb") as f:
			st.download_button(
				label="Download PDF",
				data=f.read(),
				file_name=os.path.basename(output_path),
				mime="application/pdf",
			)

with right:
	if st.button("Generate DOCX"):
		persisted = save_uploaded_images(uploaded_images or [])
		report_data = build_report_data(persisted)
		output_path = generate_docx_report(report_data)
		st.success(f"DOCX generated: {os.path.basename(output_path)}")
		with open(output_path, "rb") as f:
			st.download_button(
				label="Download DOCX",
				data=f.read(),
				file_name=os.path.basename(output_path),
				mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
			)
