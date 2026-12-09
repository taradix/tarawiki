FROM mediawiki:1.47.0-fpm-alpine
# Links the ghcr package to the repository.
LABEL org.opencontainers.image.source=https://github.com/taradix/tarawiki

# The base image only ships the MySQL driver.
RUN apk add --no-cache libpq \
 && apk add --no-cache --virtual .build-deps $PHPIZE_DEPS postgresql-dev \
 && docker-php-ext-install pgsql \
 && apk del .build-deps

COPY docker-entrypoint.sh /
ENTRYPOINT ["/docker-entrypoint.sh"]

CMD ["php-fpm"]
