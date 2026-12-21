TaraWiki
========

.. image:: https://github.com/taradix/tarawiki/actions/workflows/test.yml/badge.svg
   :target: https://github.com/taradix/tarawiki/actions/workflows/test.yml
   :alt: Test

Community wiki with visual editing.

Setup
-----

Copy ``.env.example`` to ``.env`` and fill in the values:

.. code-block:: text

    cp .env.example .env

Issue the first certificate, as described in `taracert
<https://github.com/taradix/taracert#first-certificate>`_.

Deploy:

.. code-block:: text

    make deploy

Backups
-------

`Borgmatic <https://torsion.org/borgmatic/>`_ backs up the wiki's database,
its uploads, without their thumbnails, and ``LocalSettings.php``, with its
secret key.

It backs up before every upgrade, before MediaWiki updates its database, and
every night at ``BORGMATIC_HOUR`` (01:00 by default) in ``TZ``, to the
``borgmatic-repository`` volume and, in production, to two other hosts. It
keeps archives for 7 days, 4 weeks and 6 months. They're encrypted with
``BORG_PASSPHRASE``, so keep a copy of it, and of ``.env``, somewhere safe.

To restore, stop MediaWiki, restore the database, the uploads and
``LocalSettings.php``, then start MediaWiki again:

.. code-block:: text

    docker compose stop nginx mediawiki
    docker compose exec borgmatic borgmatic restore --archive latest
    docker compose run --rm --no-deps \
        --volume mediawiki-config:/backup/mediawiki-config \
        --volume mediawiki-images:/backup/mediawiki-images \
        --entrypoint borgmatic borgmatic \
        extract --archive latest --path backup --destination /
    docker compose start mediawiki nginx


Contributing
------------

See `how to contribute <https://github.com/taradix/.github/blob/main/docs/CONTRIBUTING.md>`_.
