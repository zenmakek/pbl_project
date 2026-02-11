import json
import os
from typing import Set


class SubmissionStorage:
    """Handle storage and retrieval of processed submission IDs."""

    def __init__(self, file_path: str = "processed_submissions.json"):
        self.file_path = file_path
        self.data = self._load()

    def _load(self) -> dict:
        """Load processed submissions from file."""
        if os.path.exists(self.file_path):
            try:
                with open(self.file_path, "r") as f:
                    return json.load(f)
            except json.JSONDecodeError:
                return {"uploaded": []}
        return {"uploaded": []}

    def _save(self):
        """Save processed submissions to file."""
        with open(self.file_path, "w") as f:
            json.dump(self.data, f, indent=2)

    def is_processed(self, submission_id: str) -> bool:
        """Check if submission has already been processed."""
        return str(submission_id) in self.data.get("uploaded", [])

    def mark_as_processed(self, submission_id: str):
        """Mark a submission as processed."""
        if "uploaded" not in self.data:
            self.data["uploaded"] = []

        submission_id_str = str(submission_id)
        if submission_id_str not in self.data["uploaded"]:
            self.data["uploaded"].append(submission_id_str)
            self._save()

    def get_all_processed(self) -> Set[str]:
        """Get all processed submission IDs."""
        return set(self.data.get("uploaded", []))

    def get_stats(self) -> dict:
        """Get statistics about processed submissions."""
        return {
            "total_uploaded": len(self.data.get("uploaded", []))
        }
