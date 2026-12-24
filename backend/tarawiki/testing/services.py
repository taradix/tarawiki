"""Service fixtures."""

import os
import ssl
from functools import partial
from http.client import HTTPSConnection

import pytest
from pytest_xdocker.compose import ComposeServer, PullPolicy
from pytest_xdocker.docker import docker


@pytest.fixture(scope="session")
def env_vars(compose_project_name):
    """Environment variables for the services.

    Static because they are persisted in volumes, e.g. database-data.
    """
    return {
        "COMPOSE_PROJECT_NAME": compose_project_name,
        "BORG_PASSPHRASE": "test",
        "SERVER_HOSTNAME": "test.local",
        "CERT_SELF_SIGNED": "1",
        "CERT_RELOAD_INTERVAL": "1",
        "DBNAME": "test",
        "DBUSER": "test",
        "DBPASS": "test",
        "MW_ADMIN_PASS": "testtesttest",
        "MW_ADMIN_EMAIL": "admin@test.local",
    }


@pytest.fixture(scope="session")
def env_file(env_vars, request):
    """Environment file containing `env_vars`.

    Cached for troubleshooting purposes.
    """
    env_file = request.config.cache.makedir("tarawiki") / "env"
    with env_file.open("w") as f:
        for k, v in env_vars.items():
            f.write(f"{k}={v}\n")

    return env_file


@pytest.fixture(scope="session")
def compose_server(env_file, process, request):
    """Compose server built from source, or for the prebuilt images tagged IMAGE_TAG."""
    image_tag = os.environ.get("IMAGE_TAG")
    return partial(
        ComposeServer,
        env_file=env_file,
        compose_files=[request.config.rootpath.parent / "compose.yml"],
        build=not image_tag,
        pull=PullPolicy.MISSING if image_tag else None,
        process=process,
    )


@pytest.fixture(scope="session")
def borgmatic_service(compose_server, database_service, nginx_service):
    """Borgmatic service fixture, backing up to the borgmatic-repository volume."""
    server = compose_server("crond: crond")
    with server.run("borgmatic") as service:
        # Like its cron command, since borgmatic-init only ran before mediawiki-init.
        docker.exec_(service.name).with_command("borgmatic", "repo-create", "--encryption", "repokey-blake2").execute()
        yield service


@pytest.fixture(scope="session")
def database_service(compose_server):
    """Database service fixture."""
    server = compose_server("database system is ready to accept connections")
    with server.run("database") as service:
        yield service


@pytest.fixture(scope="session")
def database_exporter_service(compose_server):
    """Database-exporter service fixture."""
    server = compose_server("Listening on")
    with server.run("database-exporter") as service:
        yield service


@pytest.fixture(scope="session")
def certbot_service(compose_server):
    """Certbot service fixture, with a self-signed dev cert."""
    server = compose_server("Ready")
    with server.run("certbot") as service:
        yield service


@pytest.fixture(scope="session")
def nginx_service(compose_server):
    """Nginx service fixture, with mediawiki behind it."""
    server = compose_server("start worker process")
    with server.run("nginx") as service:
        yield service


@pytest.fixture(scope="session")
def mediawiki_exporter_service(compose_server, nginx_service):
    """Mediawiki-exporter service fixture."""
    server = compose_server("Mediawiki exporter started")
    with server.run("mediawiki-exporter") as service:
        yield service


@pytest.fixture
def nginx_client(nginx_service):
    """Client to the nginx service fixture, over the self-signed dev cert."""
    client = HTTPSConnection(nginx_service.ip, timeout=5, context=ssl._create_unverified_context())  # noqa: S323
    yield client
    client.close()
