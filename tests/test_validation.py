import pytest

from app.validation import InvalidURLError, validate_url


def test_valid_url_is_accepted():
    assert validate_url("https://example.com/page", resolve=False) == "https://example.com/page"


def test_missing_scheme_gets_https():
    assert validate_url("example.com", resolve=False) == "https://example.com"


@pytest.mark.parametrize("bad", ["", "   ", "ftp://example.com", "not a url", "http://localhost:8000",
                                 "http://127.0.0.1", "http://192.168.1.5", "http://10.0.0.1/admin"])
def test_invalid_or_private_urls_are_rejected(bad):
    with pytest.raises(InvalidURLError):
        validate_url(bad, resolve=False)
