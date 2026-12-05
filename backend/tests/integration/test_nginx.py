"""Integration tests for the nginx service."""

from http.client import HTTPConnection


def test_nginx_redirects_http_to_https(nginx_service):
    """The nginx service should redirect HTTP to HTTPS."""
    client = HTTPConnection(nginx_service.ip, timeout=5)
    client.request("GET", "/")
    response = client.getresponse()

    assert response.status == 301
    assert response.headers["location"] == f"https://{nginx_service.ip}/"


def test_nginx_serves_the_wiki(nginx_client, env_vars):
    """The nginx service should serve the wiki's main page from mediawiki."""
    nginx_client.request("GET", "/index.php?title=Main_Page", headers={"Host": env_vars["SERVER_HOSTNAME"]})
    response = nginx_client.getresponse()

    assert response.status == 200
    assert "text/html" in response.headers["content-type"]


def test_nginx_status(nginx_service):
    """The nginx service should expose its status on the internal port."""
    client = HTTPConnection(nginx_service.ip, 8080, timeout=5)
    client.request("GET", "/nginx_status")
    response = client.getresponse()

    assert response.status == 200
    assert b"Active connections" in response.read()
