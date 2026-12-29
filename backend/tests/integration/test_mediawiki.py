"""Integration tests for the mediawiki service."""

import json
from http.client import HTTPConnection

STATISTICS = "/api.php?action=query&meta=siteinfo&siprop=statistics&format=json"


def test_mediawiki_api(nginx_client, compose_env):
    """The MediaWiki API should report the site statistics."""
    nginx_client.request("GET", STATISTICS, headers={"Host": compose_env["SERVER_HOSTNAME"]})
    response = nginx_client.getresponse()

    assert response.status == 200
    assert "pages" in json.loads(response.read())["query"]["statistics"]


def test_mediawiki_api_internal(nginx_service):
    """The MediaWiki API should answer on nginx's internal port, for mediawiki-exporter."""
    client = HTTPConnection(nginx_service.ip, 8080, timeout=5)
    client.request("GET", STATISTICS)
    response = client.getresponse()

    assert response.status == 200
    assert "pages" in json.loads(response.read())["query"]["statistics"]


def test_mediawiki_login_is_local_without_provider(nginx_client, compose_env):
    """Without OIDC_SERVER_URL, the login page should offer only the local sign-in."""
    nginx_client.request("GET", "/index.php?title=Special:UserLogin", headers={"Host": compose_env["SERVER_HOSTNAME"]})
    response = nginx_client.getresponse()

    assert response.status == 200
    body = response.read().decode()
    assert "pluggableauthlogin" not in body.lower()
    assert 'name="wpPassword"' in body
