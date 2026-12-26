# Статический лендинг Шехерезады — отдаётся Caddy.
# Railway подставляет порт в переменную PORT.
FROM caddy:2-alpine
WORKDIR /srv
COPY . /srv
RUN rm -rf /srv/Dockerfile /srv/README.md /srv/railway.json /srv/src && mv /srv/Caddyfile /etc/caddy/Caddyfile
CMD ["caddy", "run", "--config", "/etc/caddy/Caddyfile"]
