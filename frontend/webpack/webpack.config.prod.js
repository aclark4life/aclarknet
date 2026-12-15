const Webpack = require("webpack");
const { merge } = require("webpack-merge");
const MiniCssExtractPlugin = require("mini-css-extract-plugin");
const common = require("./webpack.common.js");
const sassLoader = require("./sass-loader.js");

module.exports = merge(common, {
  mode: "production",
  devtool: "source-map",
  bail: true,
  // webpack's 244 KiB default is below what Bootstrap's CSS or react-dom
  // weigh alone. Budget just above today's sizes (largest asset 1.82 MiB,
  // app entrypoint 2.62 MiB, mostly Font Awesome's JS icons) so growth
  // still warns.
  performance: {
    maxAssetSize: 2 * 1024 * 1024,
    maxEntrypointSize: 3 * 1024 * 1024,
  },
  output: {
    filename: "js/[name].[chunkhash:8].js",
    chunkFilename: "js/[name].[chunkhash:8].chunk.js",
  },
  plugins: [
    new Webpack.DefinePlugin({
      "process.env.NODE_ENV": JSON.stringify("production"),
    }),
    new MiniCssExtractPlugin({
      filename: "css/[name].[contenthash].css",
      chunkFilename: "css/[id].[contenthash].css",
    }),
  ],
  module: {
    rules: [
      {
        test: /\.js$/,
        exclude: /node_modules/,
        use: "babel-loader",
      },
      {
        test: /\.s?css/i,
        use: [
          MiniCssExtractPlugin.loader,
          "css-loader",
          "postcss-loader",

          sassLoader,

        ],
      },
    ],
  },
});
