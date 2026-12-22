import pytest
from fastapi.testclient import TestClient

from week2_api.main import app
from week2_api.store import store


@pytest.fixture(autouse=True)
# Decorator: "this is a fixture". autouse=True means pytest runs it before
# every test automatically, without each test asking for it.
def empty_store() -> None:
    """start every test with new data"""
    print("Empty store is running")
    store.reset()


@pytest.fixture
# Decorator: "this is a fixture". No autouse, so it only runs for tests
# that ask for it by having a parameter called client.
def client() -> TestClient:
    """A fake browser that sends requests to the app without a server."""
    return TestClient(app)
