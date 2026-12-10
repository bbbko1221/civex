const path = require("path");
const fs = require("fs");

const nextConfig = {
  reactStrictMode: true,
  transpilePackages: ["three", "cesium"],
  env: {
    CESIUM_BASE_URL: "/cesium/",
  },
  webpack: (config, {isServer}) => {
    if (!isServer) {
      config.resolve.alias["cesium"] = path.join(__dirname, "node_modules/cesium/Source");
      config.resolve.alias["cesium/Build/Cesium"] = path.join(__dirname, "node_modules/cesium/Source");
    }

    config.plugins.push({
      apply: (compiler) => {
        compiler.hooks.make.tapAsync("CopyCesiumAssets", (compilation, callback) => {
          const cesiumBuildPath = path.join(__dirname, "node_modules/cesium/Build/Cesium");
          const publicCesiumPath = path.join(__dirname, "public/cesium");

          if (!fs.existsSync(publicCesiumPath)) {
            fs.mkdirSync(publicCesiumPath, {recursive: true});
          }

          if (fs.existsSync(cesiumBuildPath)) {
            fs.mkdirSync(publicCesiumPath, {recursive: true});
            // Cesium a besoin de ses dossiers Workers/Assets/Widgets/ThirdParty :
            // une copie des seuls fichiers à la racine produit une carte noire.
            for (const entry of fs.readdirSync(cesiumBuildPath, {withFileTypes: true})) {
              const src = path.join(cesiumBuildPath, entry.name);
              const dest = path.join(publicCesiumPath, entry.name);
              if (entry.isDirectory()) {
                fs.cpSync(src, dest, {recursive: true});
              } else {
                fs.copyFileSync(src, dest);
              }
            }
          }

          callback();
        });
      },
    });

    return config;
  },
  images: {
    remotePatterns: [
      {
        protocol: "https",
        hostname: "server.arcgisonline.com",
      },
      {
        protocol: "https",
        hostname: "tile.openstreetmap.org",
      },
    ],
  },
};

module.exports = nextConfig;
