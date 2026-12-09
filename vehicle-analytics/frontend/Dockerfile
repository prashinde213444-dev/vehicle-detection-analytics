FROM node:22-alpine AS build
WORKDIR /app
COPY package*.json ./
RUN npm install
COPY . .
ARG VITE_DASHBOARD_REFRESH_MS=3000
ENV VITE_DASHBOARD_REFRESH_MS=$VITE_DASHBOARD_REFRESH_MS
RUN npm run build

FROM nginx:1.27-alpine
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /app/dist /usr/share/nginx/html
EXPOSE 80
