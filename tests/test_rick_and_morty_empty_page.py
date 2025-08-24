import pytest
import requests
from CarlaPythonAPISnippet.main import get_with_retry, is_empty_response

import pytest
from requests.exceptions import HTTPError

def test_rick_and_morty_page_2500():
    url = "https://rickandmortyapi.com/api/character/?page=2500"
    with pytest.raises(HTTPError):
        get_with_retry(url, timeout=5, max_retries=2)
