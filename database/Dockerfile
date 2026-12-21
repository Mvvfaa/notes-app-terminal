FROM postgres:16-alpine
# Files in this folder run automatically the first time the database starts
COPY init.sql /docker-entrypoint-initdb.d/
