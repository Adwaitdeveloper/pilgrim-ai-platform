import json
from pathlib import Path
DATA = Path(__file__).resolve().parents[2] / "data" / "catalog.json"
def _data():
    return json.loads(DATA.read_text(encoding="utf-8"))
def products():
    return _data()["products"]
def ingredients():
    return _data()["ingredients"]
def product_map():
    return {p["id"]: p for p in products()}
