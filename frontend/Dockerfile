# Stage 1: Build the Angular application
FROM node:20 AS build

WORKDIR /app

COPY package*.json ./

RUN npm ci --legacy-peer-deps

COPY . .

ARG BUILD_CONFIG=production
RUN npm run build -- "--configuration=${BUILD_CONFIG}"

# Stage 2: Serve the application with Nginx
FROM nginx:alpine

# Copy the build artifacts from the correct directory (nested browser folder)
COPY --from=build /app/dist/jornalismo-angular/browser /usr/share/nginx/html
COPY nginx.conf /etc/nginx/nginx.conf

EXPOSE 80

HEALTHCHECK --interval=30s --timeout=3s --start-period=10s --retries=3 CMD wget -qO- http://localhost/livez >/dev/null || exit 1
