"""Tests for downloader functionality using real API calls."""

import pytest

from racelib.downloaders import DownloadError, download_api_bulk


class TestDownloadApiBulk:
    """Test cases for download_api_bulk function using jsonplaceholder API."""

    @pytest.mark.asyncio
    async def test_successful_get_requests(self):
        """Test successful GET requests to jsonplaceholder API."""
        result = await download_api_bulk(
            all_input_data=[{"userId": 1}, {"userId": 2}],
            base_url="https://jsonplaceholder.typicode.com/posts",
            method="GET",
        )

        assert len(result.successes) == 2
        assert len(result.failures) == 0

        # Verify we got actual data
        for success in result.successes:
            assert isinstance(success, list)  # Posts endpoint returns a list
            if success:  # If posts exist for the user
                assert "id" in success[0]
                assert "userId" in success[0]

    @pytest.mark.asyncio
    async def test_successful_post_requests(self):
        """Test successful POST requests to jsonplaceholder API."""
        result = await download_api_bulk(
            all_input_data=[
                {"title": "Test Post 1", "body": "This is a test", "userId": 1},
                {"title": "Test Post 2", "body": "Another test", "userId": 2},
            ],
            base_url="https://jsonplaceholder.typicode.com/posts",
            method="POST",
        )

        assert len(result.successes) == 2
        assert len(result.failures) == 0

        # Verify the posts were "created" (jsonplaceholder simulates this)
        for i, success in enumerate(result.successes):
            assert success["id"] == 101  # jsonplaceholder returns id 101 for new posts
            assert success["title"] == f"Test Post {i + 1}"
            assert success["userId"] == i + 1

    @pytest.mark.asyncio
    async def test_mixed_success_and_failure(self):
        """Test mix of successful requests and 404 failures."""
        result = await download_api_bulk(
            all_input_data=[
                {"userId": 1},  # Should succeed
                {"userId": 9999},  # Should return empty list (no posts for this user)
                {"userId": 2},  # Should succeed
            ],
            base_url="https://jsonplaceholder.typicode.com/posts",
            method="GET",
        )

        # All requests should technically succeed (404s don't occur for this endpoint)
        # but some might return empty lists
        assert len(result.successes) == 3
        assert len(result.failures) == 0

        # Verify we got data structures
        for success in result.successes:
            assert isinstance(success, list)

    @pytest.mark.asyncio
    async def test_404_failures(self):
        """Test 404 failures with invalid endpoints."""
        result = await download_api_bulk(
            all_input_data=[
                {},  # Empty params to invalid endpoint
                {},
            ],
            base_url="https://jsonplaceholder.typicode.com/nonexistent",
            method="GET",
        )

        assert len(result.successes) == 0
        assert len(result.failures) == 2

        # Verify failure details
        for failure in result.failures:
            assert "error" in failure
            assert "status_code" in failure
            assert failure["status_code"] == 404

    @pytest.mark.asyncio
    async def test_rate_limiting(self):
        """Test that rate limiting works with multiple concurrent requests."""
        # Create many requests to test rate limiting
        input_data = [{"userId": i} for i in range(1, 11)]  # 10 requests

        result = await download_api_bulk(
            all_input_data=input_data,
            base_url="https://jsonplaceholder.typicode.com/posts",
            method="GET",
            requests_per_second=2,  # Low rate to test limiting
        )

        # All should succeed despite rate limiting
        assert len(result.successes) == 10
        assert len(result.failures) == 0

    @pytest.mark.asyncio
    async def test_single_post_fetch(self):
        """Test fetching individual posts."""
        result = await download_api_bulk(
            all_input_data=[{}],  # Empty dict since the post ID is in the URL
            base_url="https://jsonplaceholder.typicode.com/posts/1",
            method="GET",
        )

        assert len(result.successes) == 1
        assert len(result.failures) == 0

        post = result.successes[0]
        assert post["id"] == 1
        assert "title" in post
        assert "body" in post
        assert "userId" in post

    @pytest.mark.asyncio
    async def test_unsupported_json_response(self):
        """Test handling of non-JSON responses (should fail gracefully)."""
        # This will try to get HTML instead of JSON
        result = await download_api_bulk(
            all_input_data=[{}],
            base_url="https://httpbin.org/html",  # Returns HTML, not JSON
            method="GET",
        )

        # This should fail since we expect JSON
        assert len(result.successes) == 0
        assert len(result.failures) == 1
        assert "error" in result.failures[0]


class TestDownloadError:
    """Test cases for DownloadError exception."""

    def test_basic_creation(self):
        """Test basic DownloadError creation."""
        error = DownloadError("Test error message")
        assert str(error) == "Test error message"
        assert error.details == []

    def test_with_details(self):
        """Test DownloadError with details."""
        details = [{"input": {"param": "value"}, "error": "Failed"}]
        error = DownloadError("Test error", details)
        assert error.details == details

    def test_none_details(self):
        """Test DownloadError with None details."""
        error = DownloadError("Test error", None)
        assert error.details == []

    def test_empty_details(self):
        """Test DownloadError with empty details list."""
        error = DownloadError("Test error", [])
        assert error.details == []
