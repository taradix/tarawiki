"""Integration tests for the mediawiki-exporter service."""

import urllib.error
import urllib.request

from pytest_xdocker.retry import retry


def test_mediawiki_exporter_metrics(mediawiki_exporter_service):
    """The mediawiki-exporter service should report the wiki's statistics."""

    def get_metrics():
        with urllib.request.urlopen(f"http://{mediawiki_exporter_service.ip}:8000/metrics", timeout=5) as resp:
            metrics = resp.read().decode()
        assert "mediawiki_statistics_pages" in metrics
        return metrics

    retry(get_metrics).catching((urllib.error.URLError, AssertionError))
