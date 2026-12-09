{
  description = "Claude Desktop for NixOS (unofficial)";

  inputs.nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";

  outputs =
    { self, nixpkgs }:
    let
      system = "x86_64-linux";

      # Claude Desktop is unfree. Allow just this package, so users don't have
      # to set allowUnfree themselves.
      pkgs = import nixpkgs {
        inherit system;
        config.allowUnfreePredicate =
          pkg:
          builtins.elem (nixpkgs.lib.getName pkg) [
            "claude-desktop"
            "claude-desktop-unwrapped"
          ];
      };

      claude-desktop = pkgs.callPackage ./packages/claude-desktop/package.nix { };
    in
    {
      packages.${system} = {
        inherit claude-desktop;
        default = claude-desktop;
      };

      nixosModules.default = import ./modules/claudenix.nix self;

      apps.${system}.update = {
        type = "app";
        program = nixpkgs.lib.getExe (
          pkgs.writeShellScriptBin "claudenix-update" ''
            exec ${pkgs.python3}/bin/python3 ${./packages/claude-desktop/update.py} "$@"
          ''
        );
        meta.description = "Update hashes.json to the latest Claude Desktop release";
      };

      formatter.${system} = pkgs.nixfmt;
    };
}
