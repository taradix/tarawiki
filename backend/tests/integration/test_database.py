"""Integration tests for the database service."""

from subprocess import CalledProcessError

import pytest
from pytest_xdocker.docker import docker
from pytest_xdocker.retry import retry

from tarawiki.testing.psql import psql


def run_psql(compose_env, database_service, sql, password):
    """Run `sql` with psql in the database container as DBUSER."""
    query = (
        psql
        .with_host(database_service.ip)
        .with_username(compose_env["DBUSER"])
        .with_dbname(compose_env["DBNAME"])
        .with_command(sql)
    )
    return docker.exec_(database_service.name).with_env("PGPASSWORD", password).with_command(*query).execute()


def test_database_version(compose_env, database_service):
    """The database service should accept connections as DBUSER."""
    result = retry(run_psql, compose_env, database_service, "SELECT VERSION();", compose_env["DBPASS"]).catching(
        CalledProcessError
    )
    assert "PostgreSQL" in result


def test_database_mediawiki_tables(compose_env, database_service, nginx_service):
    """The mediawiki schema should exist after mediawiki-init installs it."""
    result = run_psql(compose_env, database_service, "SELECT tablename FROM pg_tables;", compose_env["DBPASS"])
    assert "page" in result.split()


def test_database_rejects_bad_credentials(compose_env, database_service):
    """The database service should reject connections with the wrong password."""
    with pytest.raises(CalledProcessError):
        run_psql(compose_env, database_service, "SELECT 1;", "wrongpassword")
