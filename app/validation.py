"""URL validation. Rejects bad schemes and addresses that point at private networks (SSRF)."""
import ipaddress
import socket
from urllib.parse import urlparse


class InvalidURLError(ValueError):
    """Raised when the URL given by the user cannot be audited."""


def _is_private(ip_text: str) -> bool:
    ip = ipaddress.ip_address(ip_text)
    return (ip.is_private or ip.is_loopback or ip.is_link_local
            or ip.is_reserved or ip.is_multicast or ip.is_unspecified)


def validate_url(url: str, resolve: bool = True) -> str:
    """Return a clean URL, or raise InvalidURLError with a clear message."""
    if not isinstance(url, str) or not url.strip():
        raise InvalidURLError("URL is empty.")
    url = url.strip()
    if "://" not in url:
        url = "https://" + url          # be forgiving: "example.com" -> https://example.com
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https"):
        raise InvalidURLError("Only http and https URLs are supported.")
    host = parsed.hostname
    if not host or "." not in host and host != "localhost":
        raise InvalidURLError("URL has no valid host name.")
    if host.lower() == "localhost":
        raise InvalidURLError("Local addresses are not allowed.")
    try:
        ipaddress.ip_address(host)       # is the host a literal IP address?
        is_ip = True
    except ValueError:
        is_ip = False
    if is_ip:
        if _is_private(host):
            raise InvalidURLError("Private or local addresses are not allowed.")
        return url
    if resolve:
        try:
            infos = socket.getaddrinfo(host, None)
        except socket.gaierror:
            raise InvalidURLError(f"Could not resolve host '{host}'.")
        for info in infos:
            if _is_private(info[4][0]):
                raise InvalidURLError("Host resolves to a private address, not allowed.")
    return url
