# ClaudeNix

Claude Desktop for NixOS, packaged from Anthropic's official Linux `.deb`.

This is an unofficial project and is not affiliated with Anthropic. Claude
Desktop is proprietary software; this repository contains no Anthropic code or
binaries, only the instructions to download and run them.

Supports `x86_64-linux` and `aarch64-linux`.

## Install

Add the input to your `flake.nix`, and pass `inputs` on to your modules:

```nix
{
  inputs = {
    nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";
    claudenix.url = "github:audixdev/ClaudeNix";
  };

  outputs = { nixpkgs, ... }@inputs: {
    nixosConfigurations.myhost = nixpkgs.lib.nixosSystem {
      specialArgs = { inherit inputs; };
      modules = [ ./configuration.nix ];
    };
  };
}
```

Then in `configuration.nix` (or any other module):

```nix
{ inputs, ... }:
{
  imports = [ inputs.claudenix.nixosModules.default ];

  programs.claudenix.enable = true;
}
```

Rebuild, and Claude shows up in your application menu.

### Home Manager

To install Claude for your user only, import the Home Manager module instead.
Pass `inputs` on with `extraSpecialArgs` (standalone Home Manager) or
`home-manager.extraSpecialArgs` (Home Manager as a NixOS module), then:

```nix
{ inputs, ... }:
{
  imports = [ inputs.claudenix.homeModules.default ];

  programs.claudenix.enable = true;
}
```

It takes the same options as the NixOS module. Home Manager cannot load kernel
modules, so for Cowork also load `vhost_vsock` system-wide: on NixOS, set
`boot.kernelModules = [ "vhost_vsock" ];`; elsewhere, run
`sudo modprobe vhost_vsock` (add it to `/etc/modules-load.d/` to keep it
across reboots).

To try it without installing:

```bash
nix run github:audixdev/ClaudeNix
```

## Options

| Option | Default | Description |
|---|---|---|
| `programs.claudenix.enable` | `false` | Install Claude Desktop. |
| `programs.claudenix.cowork.enable` | `true` | Install QEMU and load `vhost_vsock` for Cowork (Home Manager: QEMU only, see above). Needs a CPU with virtualisation (KVM). Set to `false` to save disk space. |
| `programs.claudenix.package` | this flake's package | Override the package. |

To always pass extra flags to the app:

```nix
programs.claudenix.package =
  inputs.claudenix.packages.${pkgs.stdenv.hostPlatform.system}.default.override {
    commandLineArgs = "--ozone-platform=x11";
  };
```

## Updating

On your system, pull the latest version and rebuild:

```bash
nix flake update claudenix
```

```bash
sudo nixos-rebuild switch --flake .
```

Or, with standalone Home Manager:

```bash
home-manager switch --flake .
```

## Maintaining

A [GitHub Actions workflow](.github/workflows/update.yml) checks Anthropic's APT
repository every day. When a new release is out for every architecture, it updates `packages/claude-desktop/hashes.json`,
checks that the package still builds, and pushes the commit. It also publishes a
[release](https://github.com/audixdev/ClaudeNix/releases) for each new version.

To run it by hand, open **Actions → Update Claude Desktop → Run workflow** on
GitHub. Or locally, from the repository root:

```bash
nix run .#update
```

The workflow only updates Claude Desktop. Update `nixpkgs` now and then too:

```bash
nix flake update
```

| File | Purpose |
|---|---|
| `flake.nix` | Flake outputs |
| `modules/claudenix.nix` | The `programs.claudenix` NixOS module |
| `modules/home-manager.nix` | The `programs.claudenix` Home Manager module |
| `packages/claude-desktop/package.nix` | How the `.deb` is turned into a Nix package |
| `packages/claude-desktop/hashes.json` | Pinned version, and a URL and hash per architecture |
| `packages/claude-desktop/update.py` | Updates `packages/claude-desktop/hashes.json` |

## License

The packaging code in this repository is licensed under the
[GPL-3.0](LICENSE). This does not cover Claude Desktop itself.