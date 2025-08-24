import pytest
from CarlaPythonAPISnippet.main import is_empty_response


def test_is_empty_response_error():
    data = {"error": "There is nothing here"}
    assert is_empty_response(data) is True

def test_is_empty_response_nonempty():
    data = {"results": [{"id": 1}]}
    assert is_empty_response(data) is False

def test_is_empty_response_missing():
    data = {}
    assert is_empty_response(data) is False
