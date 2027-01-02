# TaraWiki

[![Test](https://github.com/taradix/tarawiki/actions/workflows/test.yml/badge.svg)](https://github.com/taradix/tarawiki/actions/workflows/test.yml)

Community wiki with visual editing.

## Setup

Copy `.env.example` to `.env` and fill in the values:

```text
cp .env.example .env
```

Issue the first certificate, as described in [taracert](https://github.com/taradix/taracert#first-certificate).

Deploy:

```text
make deploy
```

## Backups

[Borgmatic](https://torsion.org/borgmatic/) backs up the wiki's database,
its uploads, without their thumbnails, and `LocalSettings.php`, with its
secret key.

It backs up before every upgrade, before MediaWiki updates its database, and
every night at `BORGMATIC_HOUR` (01:00 by default) in `TZ`, to the
`borgmatic-repository` volume and, in production, to two other hosts. It
keeps archives for 7 days, 4 weeks and 6 months. They're encrypted with
`BORG_PASSPHRASE`, so keep a copy of it, and of `.env`, somewhere safe.

To restore from the volume, stop MediaWiki, restore the database, the uploads
and `LocalSettings.php`, then start MediaWiki again:

```text
docker compose stop nginx mediawiki
docker compose exec borgmatic borgmatic restore --repository volume --archive latest
docker compose exec borgmatic borgmatic extract --repository volume --archive latest --path backup --destination /
docker compose start mediawiki nginx
```
