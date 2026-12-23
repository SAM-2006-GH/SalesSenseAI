
import os
import uuid
from pathlib import Path
from io import BytesIO

import pandas as pd
from sqlalchemy.orm import Session

from database.connection import engine
from database.models import Dataset, ActivityLog


# Absolute upload directory
BASE_DIR = Path(__file__).resolve().parents[1]
UPLOAD_DIR = BASE_DIR / "storage" / "uploads"

MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB


def save_dataset(user_id, uploaded_file):

    filename = uploaded_file.name
    extension = Path(filename).suffix.lower()
    file_data = uploaded_file.getvalue()

    # Validate file type
    if extension not in [".csv", ".xlsx"]:
        return False, "Only CSV and Excel files are allowed.", None

    if not file_data:
        return False, "The uploaded file is empty.", None

    if len(file_data) > MAX_FILE_SIZE:
        return False, "File size must be below 10 MB.", None

    # Read dataset
    try:
        if extension == ".csv":
            df = pd.read_csv(BytesIO(file_data))
        else:
            df = pd.read_excel(BytesIO(file_data))

        if df.empty:
            return False, "The dataset contains no records.", None

        if len(df.columns) == 0:
            return False, "No columns found in the dataset.", None

    except Exception as e:
        return False, f"Unable to read this file: {e}", None

    # Create user upload folder
    user_folder = UPLOAD_DIR / f"user_{user_id}"
    user_folder.mkdir(parents=True, exist_ok=True)

    stored_name = f"{uuid.uuid4().hex}{extension}"
    file_path = user_folder / stored_name

    try:

        # Save physical file
        file_path.write_bytes(file_data)

        # Save database records
        with Session(engine) as db:

            dataset = Dataset(
                owner_user_id=user_id,
                filename=filename,
                stored_path=str(file_path.resolve()),
                file_type=extension,
                row_count=len(df),
                status="uploaded"
            )

            db.add(dataset)

            activity = ActivityLog(
                user_id=user_id,
                action="Dataset Uploaded",
                details=f"Uploaded dataset: {filename}"
            )

            db.add(activity)

            # Commit both records inside the session
            db.commit()

        return True, "Dataset uploaded successfully!", df.head(10)

    except Exception as e:

        if file_path.exists():
            os.remove(file_path)

        return False, f"Unable to save the dataset: {e}", None
