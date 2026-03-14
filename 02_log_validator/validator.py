#!/usr/bin/env python3
import argparse
import json
import re
from collections import Counter
from datetime import datetime
from pathlib import Path


class LogValidator:
    ALLOWED_LEVELS = {"INFO", "WARNING", "ERROR", "CRITICAL"}
    LOG_PATTERN = re.compile(
        r"^(?P<timestamp>\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}) (?P<level>[A-Z]+) (?P<message>.+)$"
    )

    def parse(self, filepath):
        path = Path(filepath)
        entries = []

        with path.open("r", encoding="utf-8") as file:
            for line in file:
                raw_line = line.strip()
                if not raw_line:
                    continue

                match = self.LOG_PATTERN.match(raw_line)
                if match:
                    entries.append(match.groupdict())
                else:
                    entries.append({"timestamp": "", "level": "", "message": raw_line})

        return entries

    def validate(self, entries):
        issues = []
        valid_entries = []

        for line_number, entry in enumerate(entries, start=1):
            reasons = []
            timestamp = entry.get("timestamp", "")
            level = entry.get("level", "")

            try:
                datetime.strptime(timestamp, "%Y-%m-%d %H:%M:%S")
            except ValueError:
                reasons.append("invalid_timestamp")

            if level not in self.ALLOWED_LEVELS:
                reasons.append("invalid_level")

            if reasons:
                issues.append(
                    {
                        "line": line_number,
                        "reasons": reasons,
                        "entry": entry,
                    }
                )
            else:
                valid_entries.append(entry)

        return {
            "total_lines": len(entries),
            "format_errors": issues,
            "valid_entries": valid_entries,
        }

    def find_anomalies(self, entries):
        error_streaks = self._find_error_streaks(entries)
        time_gaps = self._find_time_gaps(entries)

        message_counter = Counter(entry.get("message", "") for entry in entries if entry.get("message"))
        duplicates = [
            {"message": message, "count": count}
            for message, count in message_counter.most_common()
            if count > 1
        ]

        return {
            "error_streaks": error_streaks,
            "time_gaps": time_gaps,
            "duplicate_messages": duplicates,
        }

    def report(self, results):
        entries = results["entries"]
        validation = results["validation"]
        anomalies = results["anomalies"]

        anomaly_count = (
            len(anomalies["error_streaks"])
            + len(anomalies["time_gaps"])
            + len(anomalies["duplicate_messages"])
        )

        summary = {
            "total_lines": len(entries),
            "format_errors": len(validation["format_errors"]),
            "anomalies": anomaly_count,
            "top_5_repeated_messages": anomalies["duplicate_messages"][:5],
        }

        print(json.dumps(summary, ensure_ascii=False, indent=2))
        return summary

    def _find_error_streaks(self, entries):
        streaks = []
        streak_start = None
        streak_length = 0

        for index, entry in enumerate(entries, start=1):
            if entry.get("level") == "ERROR":
                if streak_start is None:
                    streak_start = index
                streak_length += 1
            else:
                if streak_length > 10:
                    streaks.append(
                        {
                            "start_line": streak_start,
                            "end_line": index - 1,
                            "count": streak_length,
                        }
                    )
                streak_start = None
                streak_length = 0

        if streak_length > 10:
            streaks.append(
                {
                    "start_line": streak_start,
                    "end_line": len(entries),
                    "count": streak_length,
                }
            )

        return streaks

    def _find_time_gaps(self, entries):
        gaps = []
        previous_timestamp = None
        previous_line = None

        for line_number, entry in enumerate(entries, start=1):
            try:
                current_timestamp = datetime.strptime(entry.get("timestamp", ""), "%Y-%m-%d %H:%M:%S")
            except ValueError:
                continue

            if previous_timestamp is not None:
                delta = (current_timestamp - previous_timestamp).total_seconds()
                if delta > 60:
                    gaps.append(
                        {
                            "from_line": previous_line,
                            "to_line": line_number,
                            "gap_seconds": int(delta),
                        }
                    )

            previous_timestamp = current_timestamp
            previous_line = line_number

        return gaps


def _resolve_input_path(raw_path):
    path = Path(raw_path)
    if path.exists():
        return path

    local_candidate = Path(__file__).resolve().parent / raw_path
    if local_candidate.exists():
        return local_candidate

    return path


def main():
    parser = argparse.ArgumentParser(description="Validate application logs and detect anomalies.")
    parser.add_argument("filepath", help="Path to the log file")
    args = parser.parse_args()

    validator = LogValidator()
    path = _resolve_input_path(args.filepath)
    entries = validator.parse(path)
    validation = validator.validate(entries)
    anomalies = validator.find_anomalies(entries)

    validator.report({"entries": entries, "validation": validation, "anomalies": anomalies})


if __name__ == "__main__":
    main()
