import json
from pathlib import Path

BASE_DIR=Path(__file__).resolve().parents[1]

DATA_DIR= BASE_DIR/ "data"

DATA_FILES = [
    "beds.json",
    "adt_events.json",
    "bed_requests.json",
    "cleaning_tasks.json",
    "occupancy_snapshots.json",
    "overrides.json",
    "bed_assignments.json"
]


def initialize_storage():


    DATA_DIR.mkdir(parents=True, exist_ok=True)
    for file_name in DATA_FILES:

        file_path = DATA_DIR / file_name

        if not file_path.exists():

            with open(file_path, "w", encoding="utf-8") as file:
                json.dump([], file, indent=4)


def load_data(file_name):


        if file_name not in DATA_FILES:
            raise   ValueError("invalid data filename")

        file_path=DATA_DIR/file_name

        if not file_path.exists():
            return []

        try:

            with open(file_path,"r",encoding="utf-8") as file:
                return json.load(file)

        except json.JSONDecodeError as error:
            raise ValueError(
                f"The file {file_name} contains invalid JSON."
            ) from error


def save_data(file_name,data):

        if file_name not in DATA_FILES:
                raise ValueError("invalid data file")

        file_path=DATA_DIR/file_name

        with open(file_path, "w", encoding="utf-8") as file:
            json.dump(data, file, indent=4, ensure_ascii=False)

