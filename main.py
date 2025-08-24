
import requests
from typing import List, Dict, Any
import time
from requests.exceptions import Timeout

class NonRetriableHTTPError(Exception):
    """Raised when a non-retriable HTTP error occurs (e.g., 401, 403, 400, 404)."""
    
    def __init__(self, status_code: int, message: str = ""):
        """Initialize the NonRetriableHTTPError exception.
        
        Args:
            status_code: The HTTP status code that caused the error.
            message: Optional custom error message. If not provided, a default message
                    will be generated using the status code.
        """
        self.status_code = status_code
        self.message = message or f"Non-retriable HTTP error: {status_code}"
        super().__init__(self.message)

def is_non_retriable_http_error(status_code: int) -> bool:
    """Check if an HTTP status code represents a non-retriable error.
    
    Args:
        status_code: The HTTP status code to check.
        
    Returns:
        True if the status code is a non-retriable error (400, 401, 403, 404),
        False otherwise.
    """
    return status_code in {400, 401, 403, 404}


def is_empty_response(data: Dict[str, Any]) -> bool:
    """Check if the API response indicates no results are available.
    
    Args:
        data: The JSON response data from the API.
        
    Returns:
        True if the response indicates no results (contains error message),
        False otherwise.
    """
    return data == {"error": "There is nothing here"}

def get_with_retry(url: str, timeout: float = 10.0, max_retries: int = 4) -> requests.Response:
    """Perform a GET request with retry logic and progressive backoff.
    
    This function will retry on timeout errors with progressive backoff,
    but will not retry on non-retriable HTTP errors (400, 401, 403, 404).
    
    Args:
        url: The URL to make the GET request to.
        timeout: Request timeout in seconds. Defaults to 10.0.
        max_retries: Maximum number of retry attempts. Defaults to 4.
        
    Returns:
        The successful HTTP response object.
        
    Raises:
        NonRetriableHTTPError: If a non-retriable HTTP error occurs.
        Timeout: If all retry attempts fail due to timeout.
        RuntimeError: If retries are exhausted without success.
        requests.HTTPError: For other HTTP errors that occur after retries.
    """
    backoff: float = 1.0
    for attempt in range(max_retries):
        try:
            resp: requests.Response = requests.get(url, timeout=timeout)
            if is_non_retriable_http_error(resp.status_code):
                raise NonRetriableHTTPError(resp.status_code, f"Non-retriable HTTP error: {resp.status_code} for {url}")
            resp.raise_for_status()
            return resp
        except NonRetriableHTTPError:
            raise
        except Timeout:
            if attempt == max_retries - 1:
                raise
            time.sleep(backoff)
            backoff *= 2
    raise RuntimeError("Failed to get a response after retries.")

def fetch_all_characters() -> List[Dict[str, Any]]:
    """Fetch all characters from the Rick and Morty API.
    
    This function iterates through all pages of the Rick and Morty character API,
    collecting all character data until no more results are available.
    
    Returns:
        A list of dictionaries, where each dictionary contains character data
        from the API response.
        
    Raises:
        NonRetriableHTTPError: If a non-retriable HTTP error occurs during requests.
        Timeout: If requests timeout and retries are exhausted.
        requests.HTTPError: For other HTTP errors.
    """
    base_url: str = "https://rickandmortyapi.com/api/character"
    characters: List[Dict[str, Any]] = []
    page: int = 1
    while True:
        url: str = f"{base_url}/?page={page}"
        resp: requests.Response = get_with_retry(url)
        data: Dict[str, Any] = resp.json()
        if is_empty_response(data):
            break
        characters.extend(data['results'])
        print(f'Result recieved from page {page}')
        if not data.get('info', {}).get('next'):
            break
        page += 1
    return characters



def main() -> None:
    """Main entry point of the application.
    
    Fetches all characters from the Rick and Morty API and prints
    the total count of characters retrieved.
    """
    all_chars: List[Dict[str, Any]] = fetch_all_characters()
    print(f"Retrieved {len(all_chars)} characters")

if __name__ == "__main__":
    main()
