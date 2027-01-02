FROM php:8.3-cli-bookworm
RUN apt-get update && apt-get install -y --no-install-recommends libzip-dev libpng-dev libjpeg62-turbo-dev libwebp-dev libfreetype6-dev \
    && docker-php-ext-configure gd --with-jpeg --with-webp --with-freetype \
    && docker-php-ext-install -j1 gd zip && rm -rf /var/lib/apt/lists/*
WORKDIR /srv/site
COPY . .
RUN mkdir -p storage public/uploads && chown www-data:www-data storage public/uploads \
    && php -r 'foreach(["gd","zip","pdo_sqlite","sodium","xmlreader","dom","tokenizer"] as $e) if (!extension_loaded($e)) exit(1);'
USER www-data
CMD ["php","-S","127.0.0.1:8180","-t","public","router.php"]
