#!/usr/bin/env python3
import json
import socket
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path

from jinja2 import Template


DEFAULT_TARGETS = [
    {"host": "google.com", "port": 80},
    {"host": "github.com", "port": 443},
    {"host": "8.8.8.8", "port": 53},
    {"host": "1.1.1.1", "port": 443},
]


class ServiceMonitor:
    def __init__(self, template_path=None):
        self.template_path = Path(template_path) if template_path else Path(__file__).with_name("report_template.html")

    def check(self, host, port, timeout=3):
        started = time.perf_counter()
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        try:
            with socket.create_connection((host, int(port)), timeout=timeout):
                latency_ms = round((time.perf_counter() - started) * 1000, 2)
                status = "UP"
        except OSError:
            latency_ms = None
            status = "DOWN"

        return {
            "host": host,
            "port": int(port),
            "status": status,
            "latency_ms": latency_ms,
            "timestamp": timestamp,
        }

    def check_many(self, targets):
        targets = list(targets)
        if not targets:
            return []

        def _check_target(target):
            return self.check(
                host=target["host"],
                port=target["port"],
                timeout=target.get("timeout", 3),
            )

        max_workers = min(16, len(targets))
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            return list(executor.map(_check_target, targets))

    def generate_report(self, results, output_path):
        output = Path(output_path)
        template = Template(self.template_path.read_text(encoding="utf-8"))
        html = template.render(results=results, generated_at=datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        output.write_text(html, encoding="utf-8")
        return output


def main():
    monitor = ServiceMonitor()
    results = monitor.check_many(DEFAULT_TARGETS)
    output_file = Path(__file__).with_name("report.html")
    monitor.generate_report(results, output_file)

    print(json.dumps(results, indent=2, ensure_ascii=False))
    print(f"Report generated: {output_file}")


if __name__ == "__main__":
    main()
