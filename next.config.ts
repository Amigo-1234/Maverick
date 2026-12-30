import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  // Each prerender worker opens its own Postgres pool and checks migrations.
  // Keep static generation on one worker regardless of the build host's CPU count.
  experimental: { cpus: 1 },
  cacheComponents: true,
  serverExternalPackages: ["@electric-sql/pglite", "pg"],
  partialPrefetching: true,
  turbopack: {
    rules: {
      "*.css": {
        loaders: ["@tailwindcss/turbopack"],
        as: "*.css",
      },
    },
  },
};

export default nextConfig;