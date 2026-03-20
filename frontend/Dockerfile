FROM nginx:alpine

# Install envsubst (part of gettext)
RUN apk add --no-cache gettext

# Copy a custom main nginx.conf that:
#   - omits the 'user' directive (required when running as non-root)
#   - writes pid/temp files to /tmp (writable by nginx user)
#   - sends access + error logs to stdout/stderr
COPY nginx.conf /etc/nginx/nginx.conf

# Copy the server-block template (processed at container start)
COPY nginx.conf.template /etc/nginx/templates/nginx.conf.template

# Copy static assets
COPY index.html /usr/share/nginx/html/index.html

# Fix ownership so the nginx user can write to runtime dirs
RUN chown -R nginx:nginx \
        /var/cache/nginx \
        /var/log/nginx \
        /etc/nginx/conf.d \
        /usr/share/nginx/html \
    && chmod -R 755 /var/cache/nginx

USER nginx

EXPOSE 8080

# envsubst only replaces ${BACKEND_URL}; nginx vars like $host are preserved.
CMD ["/bin/sh", "-c", \
    "envsubst '${BACKEND_URL}' \
     < /etc/nginx/templates/nginx.conf.template \
     > /etc/nginx/conf.d/default.conf \
     && nginx -g 'daemon off;'"]