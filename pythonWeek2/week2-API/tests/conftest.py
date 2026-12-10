import pytest
from week2_api.store import store

@pytest.fixture(autouse=True)
# Decorator: "this is a fixture". autouse=True means pytest runs it before
# every test automatically, without each test asking for it.
def empty_store()->None:
    """start every test with new data"""
    store.reset()
    
