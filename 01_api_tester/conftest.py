import pytest
import requests


class TimeoutSession(requests.Session):
    """Session with a default timeout for every request."""

    def request(self, method, url, **kwargs):
        kwargs.setdefault("timeout", 5)
        return super().request(method, url, **kwargs)


@pytest.fixture
def base_url():
    return "https://jsonplaceholder.typicode.com"


@pytest.fixture
def session():
    client = TimeoutSession()
    yield client
    client.close()
