# OpenID Connect sign-in, with the branches matching MediaWiki.
FROM composer:2 AS extensions
ADD --keep-git-dir=false https://github.com/wikimedia/mediawiki-extensions-PluggableAuth.git#REL1_47 /extensions/PluggableAuth
ADD --keep-git-dir=false https://github.com/wikimedia/mediawiki-extensions-OpenIDConnect.git#REL1_47 /extensions/OpenIDConnect
RUN composer install --no-dev --no-plugins --working-dir=/extensions/OpenIDConnect

FROM mediawiki:1.47.0-fpm-alpine
# Links the ghcr package to the repository.
LABEL org.opencontainers.image.source=https://github.com/taradix/tarawiki

# The base image only ships the MySQL driver.
RUN apk add --no-cache libpq \
 && apk add --no-cache --virtual .build-deps $PHPIZE_DEPS postgresql-dev \
 && docker-php-ext-install pgsql \
 && apk del .build-deps

COPY --from=extensions /extensions/ /var/www/html/extensions/
# php-fpm clears the environment of PHP but for these.
RUN { echo '[www]'; \
      for v in OIDC_NAME OIDC_SERVER_URL OIDC_CLIENT_ID OIDC_CLIENT_SECRET OIDC_MIGRATE_USERS_BY_EMAIL; do \
        echo "env[$v] = \$$v"; \
      done; } > /usr/local/etc/php-fpm.d/zz-env.conf

COPY docker-entrypoint.sh /
ENTRYPOINT ["/docker-entrypoint.sh"]

CMD ["php-fpm"]
