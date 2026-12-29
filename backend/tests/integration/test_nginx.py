"""Integration tests for the nginx service."""

import socket
import ssl
from http.client import HTTPConnection

from hamcrest import equal_to, is_not
from pytest_xdocker.docker import docker
from pytest_xdocker.retry import retry


def test_nginx_redirects_http_to_https(nginx_service):
    """The nginx service should redirect HTTP to HTTPS."""
    client = HTTPConnection(nginx_service.ip, timeout=5)
    client.request("GET", "/")
    response = client.getresponse()

    assert response.status == 301
    assert response.headers["location"] == f"https://{nginx_service.ip}/"


def test_nginx_serves_the_wiki(nginx_client, compose_env):
    """The nginx service should serve the wiki's main page from mediawiki."""
    nginx_client.request("GET", "/index.php?title=Main_Page", headers={"Host": compose_env["SERVER_HOSTNAME"]})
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


def test_nginx_accepts_the_proxy_protocol(nginx_service, compose_env):
    """The nginx service should serve the wiki on 8443 after a PROXY protocol header."""
    context = ssl._create_unverified_context()  # noqa: S323
    with socket.create_connection((nginx_service.ip, 8443), timeout=5) as sock:
        sock.sendall(b"PROXY TCP4 203.0.113.7 192.0.2.1 12345 443\r\n")
        with context.wrap_socket(sock) as tls:
            host = compose_env["SERVER_HOSTNAME"]
            tls.sendall(f"GET /index.php?title=Main_Page HTTP/1.1\r\nHost: {host}\r\nConnection: close\r\n\r\n".encode())
            status_line = tls.recv(1024).split(b"\r\n", 1)[0]

    assert status_line == b"HTTP/1.1 200 OK"


def test_nginx_sets_hsts_with_preload(nginx_client, compose_env):
    """The nginx service should send a preload-eligible HSTS header."""
    nginx_client.request("GET", "/index.php?title=Main_Page", headers={"Host": compose_env["SERVER_HOSTNAME"]})
    response = nginx_client.getresponse()
    response.read()

    assert (
        response.headers["strict-transport-security"]
        == "max-age=31536000; includeSubDomains; preload"
    )


def test_nginx_sets_csp_subset(nginx_client, compose_env):
    """The nginx service should send the non-breaking CSP subset."""
    nginx_client.request("GET", "/index.php?title=Main_Page", headers={"Host": compose_env["SERVER_HOSTNAME"]})
    response = nginx_client.getresponse()
    response.read()

    assert "frame-ancestors 'self'" in response.headers["content-security-policy"]


def test_nginx_omits_deprecated_xss_protection(nginx_client, compose_env):
    """The nginx service should not send the deprecated X-XSS-Protection header."""
    nginx_client.request("GET", "/index.php?title=Main_Page", headers={"Host": compose_env["SERVER_HOSTNAME"]})
    response = nginx_client.getresponse()
    response.read()

    assert response.headers["x-xss-protection"] is None


def _served_cert(ip):
    context = ssl._create_unverified_context()  # noqa: S323
    with socket.create_connection((ip, 443), timeout=10) as sock, context.wrap_socket(sock) as tls:
        return tls.getpeercert(binary_form=True)


def test_nginx_reloads_on_cert_change(nginx_service, certbot_service):
    """nginx should pick up a rotated certificate without a Docker-socket signal."""
    before = _served_cert(nginx_service.ip)

    # Overwrite the served certificate directly on the shared volume, bypassing
    # the deploy-hook, so only the in-container watcher can trigger the reload.
    rotate = (
        "openssl req -x509 -newkey rsa:2048 -nodes -days 1 "
        "-subj /CN=rotated.test.local "
        "-keyout /etc/letsencrypt/live/privkey.pem "
        "-out /etc/letsencrypt/live/fullchain.pem"
    )
    docker.exec_(certbot_service.name).with_command("sh", "-c", rotate).execute()

    retry(_served_cert, nginx_service.ip).until(is_not(equal_to(before)))
