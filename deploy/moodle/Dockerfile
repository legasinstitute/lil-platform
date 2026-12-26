# LIL Moodle image: official PHP image + Moodle 5.3 LTS at a pinned commit + the LIL theme.
# Builds for linux/amd64 and linux/arm64 (Oracle Ampere A1).
FROM docker.io/library/php:8.3.36-apache-trixie

ARG MOODLE_COMMIT=e1db652ad257c0343e3fbb2c16c70629f91a551c

RUN apt-get update \
 && apt-get install -y --no-install-recommends git ca-certificates libpq-dev libzip-dev libpng-dev libjpeg62-turbo-dev \
      libfreetype6-dev libicu-dev libxml2-dev ghostscript \
 && docker-php-ext-configure gd --with-freetype --with-jpeg \
 && docker-php-ext-install -j"$(nproc)" pgsql intl zip gd soap exif opcache \
 && rm -rf /var/lib/apt/lists/*

# Moodle code: fetched by commit hash, so the content is fixed by Git's own integrity check.
RUN git init -q /var/www/moodle \
 && git -C /var/www/moodle fetch -q --depth 1 https://github.com/moodle/moodle.git "$MOODLE_COMMIT" \
 && git -C /var/www/moodle checkout -q FETCH_HEAD \
 && test "$(git -C /var/www/moodle rev-parse HEAD)" = "$MOODLE_COMMIT" \
 && rm -rf /var/www/moodle/.git

COPY moodle/theme/lil /var/www/moodle/public/theme/lil
COPY moodle/local/lil /var/www/moodle/public/local/lil
COPY moodle/auth/lil /var/www/moodle/public/auth/lil
COPY deploy/moodle/config.php /var/www/moodle/config.php
COPY deploy/moodle/lil_import.php /var/www/moodle/admin/cli/lil_import.php
COPY deploy/moodle/lil_oauth2.php /var/www/moodle/admin/cli/lil_oauth2.php
COPY deploy/moodle/lil_site.php /var/www/moodle/admin/cli/lil_site.php
COPY deploy/moodle/lil_task_selftest.php /var/www/moodle/admin/cli/lil_task_selftest.php
COPY deploy/moodle/lil_start.php /var/www/moodle/public/lil/start.php
COPY deploy/moodle/lil_enrol.php /var/www/moodle/public/lil/enrol.php
COPY deploy/moodle/lil_work.php /var/www/moodle/public/lil/work.php
COPY deploy/moodle/lil_logout.php /var/www/moodle/public/lil/logout.php
COPY deploy/moodle/apache-moodle.conf /etc/apache2/sites-available/000-default.conf
COPY deploy/moodle/php-moodle.ini /usr/local/etc/php/conf.d/zz-moodle.ini

RUN echo 'ServerName localhost' > /etc/apache2/conf-available/servername.conf && a2enconf servername \
 && cp "$PHP_INI_DIR/php.ini-production" "$PHP_INI_DIR/php.ini" \
 && a2enmod rewrite headers \
 && mkdir -p /var/moodledata \
 && chown -R www-data:www-data /var/moodledata \
 && chown -R root:root /var/www/moodle && chmod -R a+rX /var/www/moodle

VOLUME ["/var/moodledata"]
# Healthy when Apache and PHP answer (any HTTP status: before installation Moodle redirects to its installer).
HEALTHCHECK --interval=30s --timeout=5s --start-period=60s CMD php -r '$c = stream_context_create(["http" => ["follow_location" => 0, "ignore_errors" => true]]); $h = @get_headers("http://127.0.0.1/", false, $c); exit($h ? 0 : 1);'
