from datetime import datetime, timedelta

from validator import LogValidator


VALID_LINE_1 = "2025-03-01 10:00:01 INFO Server started"
VALID_LINE_2 = "2025-03-01 10:00:05 WARNING High memory usage: 87%"


def test_parse_correct_file(tmp_path):
    log_file = tmp_path / "ok.log"
    log_file.write_text(f"{VALID_LINE_1}\n{VALID_LINE_2}\n", encoding="utf-8")

    validator = LogValidator()
    entries = validator.parse(log_file)

    assert len(entries) == 2
    assert entries[0]["level"] == "INFO"
    assert entries[1]["message"] == "High memory usage: 87%"


def test_parse_empty_file(tmp_path):
    log_file = tmp_path / "empty.log"
    log_file.write_text("", encoding="utf-8")

    validator = LogValidator()
    entries = validator.parse(log_file)

    assert entries == []


def test_parse_file_with_bad_format(tmp_path):
    log_file = tmp_path / "bad.log"
    log_file.write_text("BROKEN LINE\n", encoding="utf-8")

    validator = LogValidator()
    entries = validator.parse(log_file)

    assert len(entries) == 1
    assert entries[0]["timestamp"] == ""
    assert entries[0]["level"] == ""


def test_validate_detects_format_and_level_errors():
    validator = LogValidator()
    entries = [
        {"timestamp": "2025-03-01 10:00:01", "level": "INFO", "message": "OK"},
        {"timestamp": "bad-ts", "level": "INFO", "message": "Broken timestamp"},
        {"timestamp": "2025-03-01 10:00:02", "level": "DEBUG", "message": "Wrong level"},
    ]

    result = validator.validate(entries)

    assert result["total_lines"] == 3
    assert len(result["format_errors"]) == 2
    assert len(result["valid_entries"]) == 1


def test_find_anomalies_detects_error_streak_gap_and_duplicates():
    validator = LogValidator()
    base_time = datetime(2025, 3, 1, 10, 0, 0)

    entries = []
    for i in range(11):
        entries.append(
            {
                "timestamp": (base_time + timedelta(seconds=i)).strftime("%Y-%m-%d %H:%M:%S"),
                "level": "ERROR",
                "message": f"Err{i}",
            }
        )

    entries.append(
        {
            "timestamp": (base_time + timedelta(seconds=140)).strftime("%Y-%m-%d %H:%M:%S"),
            "level": "INFO",
            "message": "Gap event",
        }
    )

    for i in range(5):
        entries.append(
            {
                "timestamp": (base_time + timedelta(seconds=141 + i)).strftime("%Y-%m-%d %H:%M:%S"),
                "level": "WARNING",
                "message": "Duplicate warning",
            }
        )

    anomalies = validator.find_anomalies(entries)

    assert anomalies["error_streaks"]
    assert anomalies["error_streaks"][0]["count"] == 11
    assert anomalies["time_gaps"]
    assert anomalies["time_gaps"][0]["gap_seconds"] > 60
    duplicate_messages = {item["message"]: item["count"] for item in anomalies["duplicate_messages"]}
    assert duplicate_messages["Duplicate warning"] == 5
