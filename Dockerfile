# not built or run yet (no Docker on the machine this was written on); deploy/setup.sh is the tested path's sibling for a plain VM
FROM node:22-bookworm-slim
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci --omit=dev
COPY server.mjs ./
COPY lib ./lib
COPY public ./public
COPY results ./results
ENV NODE_ENV=production HOST=0.0.0.0 PORT=4848 TRUST_PROXY=1 HOME=/tmp
EXPOSE 4848
HEALTHCHECK --interval=30s --timeout=5s --start-period=40s CMD node -e "fetch('http://127.0.0.1:4848/healthz').then(r=>process.exit(r.ok?0:1)).catch(()=>process.exit(1))"
USER node
CMD ["node", "server.mjs"]
