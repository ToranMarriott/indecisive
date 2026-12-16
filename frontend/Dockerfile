FROM node:26.13.1-alpine AS build
WORKDIR /app

# Install requirements
COPY package.json package-lock.json ./
RUN npm ci

# Copy application code and build
COPY . .
RUN npm run build

FROM nginx:1.27-alpine

# SPA fallback config + /api reverse proxy to the backend container
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /app/dist /usr/share/nginx/html

EXPOSE 80
