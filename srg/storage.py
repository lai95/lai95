import os
from typing import Iterable, List
from datetime import datetime

from PIL import Image
import streamlit as st

BASE_DATA_DIR = os.path.join(os.getcwd(), "data")
UPLOADS_DIR = os.path.join(BASE_DATA_DIR, "uploads")
REPORTS_DIR = os.path.join(BASE_DATA_DIR, "reports")


def ensure_runtime_dirs() -> None:
	os.makedirs(UPLOADS_DIR, exist_ok=True)
	os.makedirs(REPORTS_DIR, exist_ok=True)


def save_uploaded_images(files: Iterable["st.runtime.uploaded_file_manager.UploadedFile"]) -> List[str]:
	paths: List[str] = []
	for f in files:
		try:
			# Re-open bytes for saving
			f.seek(0)
			img = Image.open(f)
			base_name = f"{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}_{f.name}"
			output_path = os.path.join(UPLOADS_DIR, base_name)
			img.save(output_path)
			paths.append(output_path)
		except Exception:
			# Best-effort save raw bytes if not an image
			try:
				f.seek(0)
				base_name = f"{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}_{f.name}"
				output_path = os.path.join(UPLOADS_DIR, base_name)
				with open(output_path, "wb") as out:
					out.write(f.getbuffer())
				paths.append(output_path)
			except Exception:
				continue
	return paths
