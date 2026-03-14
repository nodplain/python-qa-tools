from unittest.mock import patch

import pytest

from monitor import ServiceMonitor


def test_check_available_host_google_com_80():
    monitor = ServiceMonitor()
    result = monitor.check("google.com", 80)

    if result["status"] == "DOWN":
        pytest.skip("Network is unavailable for external integration check")

    assert result["status"] == "UP"
    assert result["latency_ms"] is not None
    assert result["latency_ms"] > 0


def test_check_unavailable_local_port_returns_down():
    monitor = ServiceMonitor()
    result = monitor.check("localhost", 19999)

    assert result["status"] == "DOWN"


def test_check_many_returns_result_for_each_target():
    monitor = ServiceMonitor()
    results = monitor.check_many(
        [
            {"host": "google.com", "port": 80},
            {"host": "localhost", "port": 19999},
        ]
    )

    assert len(results) == 2
    assert {item["host"] for item in results} == {"google.com", "localhost"}


@patch("monitor.socket.create_connection")
def test_check_with_mock_without_real_network(mock_create_connection):
    monitor = ServiceMonitor()

    mock_create_connection.return_value.__enter__.return_value = object()
    up_result = monitor.check("mocked.example", 1234)
    assert up_result["status"] == "UP"

    mock_create_connection.side_effect = OSError("connection error")
    down_result = monitor.check("mocked.example", 1234)
    assert down_result["status"] == "DOWN"
