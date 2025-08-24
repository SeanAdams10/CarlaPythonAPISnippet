import pytest
from unittest.mock import patch, Mock
from CarlaPythonAPISnippet.main import get_with_retry
from requests.exceptions import Timeout

def test_get_with_retry_success():
    with patch('requests.get') as mock_get:
        mock_resp = Mock()
        mock_resp.raise_for_status.return_value = None
        mock_get.return_value = mock_resp
        resp = get_with_retry('http://example.com', timeout=0.1, max_retries=2)
        assert resp is mock_resp

def test_get_with_retry_timeout_then_success():
    with patch('requests.get', side_effect=[Timeout(), Mock(raise_for_status=Mock(return_value=None))]) as mock_get:
        resp = get_with_retry('http://example.com', timeout=0.1, max_retries=2)
        assert resp is not None
        assert mock_get.call_count == 2

def test_get_with_retry_all_timeouts():
    with patch('requests.get', side_effect=Timeout()):
        with pytest.raises(Timeout):
            get_with_retry('http://example.com', timeout=0.01, max_retries=3)
