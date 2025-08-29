from typing import Dict


def parse_simple_kv_log(content: str) -> Dict[str, str]:
	telemetry: Dict[str, str] = {}
	for line in content.splitlines():
		line = line.strip()
		if not line or line.startswith("#"):
			continue
		if "=" in line:
			k, v = line.split("=", 1)
			telemetry[k.strip().lower()] = v.strip()
	return telemetry


FIELD_MAP = {
	"serial": "serial_number",
	"serial_number": "serial_number",
	"wh": "wh_code",
	"wh_code": "wh_code",
	"type": "equipment_type",
	"equipment_type": "equipment_type",
}


def apply_telemetry_to_defaults(defaults: dict, telemetry: Dict[str, str]) -> dict:
	merged = dict(defaults)
	for key, value in telemetry.items():
		field = FIELD_MAP.get(key)
		if field and value:
			merged[field] = value
	return merged
