import json
import os


class JsonStore:
    def __init__(self, collection_name, base_dir="data"):
        self.base_dir = base_dir
        self.path = os.path.join(base_dir, f"{collection_name}.json")

    def _load(self):
        if not os.path.exists(self.path):
            return []
        with open(self.path, "r", encoding="utf-8") as f:
            return json.load(f)

    def _save(self, records):
        os.makedirs(self.base_dir, exist_ok=True)
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump(records, f, ensure_ascii=False, indent=2)

    def list_all(self):
        return self._load()

    def create(self, data):
        records = self._load()
        next_id = max((r["id"] for r in records), default=0) + 1
        record = {"id": next_id, **data}
        records.append(record)
        self._save(records)
        return record
