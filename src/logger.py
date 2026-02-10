import json
import os
from datetime import datetime

class Logger:
    def __init__(self, log_file: str = "failed.json"):
        self.log_file = log_file

    def log_failure(self, url: str, error: Exception):
        """Logs a failed download to a JSON file."""
        error_entry = {
            "url": url,
            "error": str(error),
            "timestamp": datetime.now().isoformat()
        }
        
        # Read existing log or create new list
        failed_log = []
        if os.path.exists(self.log_file):
            try:
                with open(self.log_file, "r") as f:
                    content = f.read()
                    if content:
                        failed_log = json.loads(content)
            except (json.JSONDecodeError, IOError):
                pass # Overwrite if corrupt or empty
        
        failed_log.append(error_entry)
        
        try:
            with open(self.log_file, "w") as f:
                json.dump(failed_log, f, indent=2)
        except IOError as e:
            print(f"Failed to write to log file {self.log_file}: {e}")
