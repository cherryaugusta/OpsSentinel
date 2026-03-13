FROM node:20-alpine AS builder
WORKDIR /app

COPY client/package.json /app/package.json
COPY client/package-lock.json /app/package-lock.json
RUN npm ci

COPY client/ /app/
RUN npm run build

FROM nginx:1.27-alpine AS runtime
COPY --from=builder /app/dist/opssentinel-client/browser/ /usr/share/nginx/html/
COPY infra/docker/nginx.conf /etc/nginx/conf.d/default.conf

EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
