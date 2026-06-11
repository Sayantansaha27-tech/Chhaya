# Governance console (Next.js). NEXT_PUBLIC_* values are baked at build time from
# .env.production (written before `gcloud run deploy --source frontend`).
FROM node:20-alpine AS builder
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci
COPY . .
RUN npm run build

FROM node:20-alpine
WORKDIR /app
ENV NODE_ENV=production
ENV HOSTNAME=0.0.0.0
COPY --from=builder /app/.next/standalone ./
COPY --from=builder /app/.next/static ./.next/static
# Cloud Run injects PORT; the standalone server honours it.
CMD ["node", "server.js"]
