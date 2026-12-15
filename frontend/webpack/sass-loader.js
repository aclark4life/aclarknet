// Shared sass-loader setup for the prod, dev, and watch configs.
module.exports = {
  loader: "sass-loader",
  options: {
    sassOptions: {
      // Bootstrap 5's own SCSS triggers Dart Sass deprecations that only
      // Bootstrap can fix; don't report warnings from node_modules.
      quietDeps: true,
      // Bootstrap 5 must be loaded with @import for variable overrides to
      // work, so our @import lines stay until Bootstrap supports @use.
      silenceDeprecations: ["import"],
    },
  },
};
