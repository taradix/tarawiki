FROM mediawiki:1.46.4-fpm-alpine
# Links the ghcr package to the repository.
LABEL org.opencontainers.image.source=https://github.com/taradix/tarawiki

COPY docker-entrypoint.sh /
ENTRYPOINT ["/docker-entrypoint.sh"]

CMD ["php-fpm"]
