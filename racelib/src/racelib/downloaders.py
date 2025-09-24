import asyncio
from typing import Any, Literal, NamedTuple

import httpx
from backoff import expo, on_exception


class DownloadError(Exception):
    """Custom exception for download errors."""

    def __init__(self, message: str, details: list[dict[str, Any]] | None = None):
        super().__init__(message)
        self.details = details or []


class DownloadResult(NamedTuple):
    """A structured, self-documenting return type for download results."""

    successes: list[dict[str, Any]]
    failures: list[dict[str, Any]]


def _is_not_retriable(e: Exception) -> bool:
    """
    Return True if we should give up on an exception, else return False to retry
    We do not retry on 4xx client errors or other unexpected errors.

    Args:
        e: The exception to evaluate.
    Returns:
        True if the exception is not retriable, False otherwise.
    """

    if isinstance(e, httpx.HTTPStatusError):
        # Do not retry on client errors 4XX client errors (BadRequest, Unauthorized, Forbidden, NotFound, etc.)
        is_client_error = 400 <= e.response.status_code < 500
        return is_client_error

    # Retry on server errors (5XX) and network errors (RequestError)
    return not isinstance(e, httpx.RequestError)


@on_exception(expo, Exception, max_tries=4, giveup=_is_not_retriable)
async def _fetch(client: httpx.AsyncClient, request_args: dict[str, Any]) -> dict[str, Any]:
    """
    Performs a single request with the backoff strategy.
    Args:
        client: An instance of httpx.AsyncClient.
        request_args: A dictionary of arguments to pass to the request method.
    Returns:
        The JSON response from the API.
    """
    response = await client.request(**request_args)
    response.raise_for_status()
    return response.json()


async def download_api_bulk(
    all_input_data: list[dict[str, Any]],
    base_url: str,
    method: Literal["GET", "POST"] = "GET",
    requests_per_second: int = 10,
    headers: dict[str, str] = None,
) -> DownloadResult:
    """
    Downloads API responses for a bulk set of inputs in parallel.
    Performs retries and rate limiting to reduce overload on the server.

    Args:
        all_input_data: A list of dictionaries for GET params or POST bodies.
        base_url: The base URL of the API endpoint.
        method: The HTTP method to use ('GET' or 'POST').
        requests_per_second: The maximum number of requests per second.
        headers: A dictionary of headers to send with each request.

    Returns:
        A DownloadResult object with lists of successes and failures.
    """
    semaphore = asyncio.Semaphore(requests_per_second)
    successes, failures = [], []

    async with httpx.AsyncClient(headers=headers) as client:

        async def fetch_wrapper(input_data: dict[str, Any]) -> Any:
            """
            A wrapper rate limiting calls to server

            Args:
                input_data: A dictionary of parameters or body data for the request.
            Returns:
                The JSON response from the API.
            """
            param_key = "params" if method.upper() == "GET" else "json"
            request_args = {"method": method, "url": base_url, param_key: input_data}
            async with semaphore:
                return await _fetch(client, request_args)

        # Kick off all fetch tasks concurrently
        tasks = [fetch_wrapper(data) for data in all_input_data]
        results = await asyncio.gather(*tasks, return_exceptions=True)

        # Process results to separate successes and failures
        for input_data, result in zip(all_input_data, results):
            if isinstance(result, Exception):
                error_details = {"input": input_data, "error": str(result)}
                if isinstance(result, httpx.HTTPStatusError):
                    error_details["status_code"] = result.response.status_code
                    error_details["response_body"] = result.response.text
                failures.append(error_details)
            else:
                successes.append(result)

    return DownloadResult(successes=successes, failures=failures)
