{
  description = "hake, a modal terminal editor with vim, emacs and nano keys: one C file";

  inputs.nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";

  outputs = { self, nixpkgs }:
    let
      systems = [ "x86_64-linux" "aarch64-linux" "x86_64-darwin" "aarch64-darwin" ];
      forAll = f: nixpkgs.lib.genAttrs systems (system: f nixpkgs.legacyPackages.${system});
      # the version is hake.c's own (#define HAKE_VERSION, near the top)
      head = builtins.substring 0 8192 (builtins.readFile ./hake.c);
      lines = builtins.filter builtins.isString (builtins.split "\n" head);
      line = builtins.head (builtins.filter (l: builtins.match "#define HAKE_VERSION .*" l != null) lines);
      version = builtins.head (builtins.match "#define HAKE_VERSION \"([^\"]+)\".*" line);
    in {
      packages = forAll (pkgs: rec {
        # the code pane runs hako when it is on PATH (nix profile install the
        # hako-code flake beside it)
        hake = pkgs.stdenv.mkDerivation {
          pname = "hake";
          inherit version;
          src = self;
          # --version's build date: the commit's, not the store's fixed 1980
          preBuild = "export SOURCE_DATE_EPOCH=${toString (self.lastModified or 315532800)}";
          buildPhase = ''
            runHook preBuild
            $CC -O2 -Wall hake.c -o hake -lpthread
            runHook postBuild
          '';
          installPhase = ''
            runHook preInstall
            install -Dm755 hake $out/bin/hake
            runHook postInstall
          '';
          doInstallCheck = true;
          installCheckPhase = "$out/bin/hake --version";
          meta = {
            description = "a modal terminal editor with vim, emacs and nano keys, and an agent pane";
            homepage = "https://mithraeum.studio";
            license = pkgs.lib.licenses.gpl3Plus;
            mainProgram = "hake";
            platforms = systems;
          };
        };
        default = hake;
      });

      apps = forAll (pkgs: {
        default = { type = "app"; program = "${self.packages.${pkgs.system}.hake}/bin/hake"; };
      });

      devShells = forAll (pkgs: {
        default = pkgs.mkShell { packages = [ pkgs.gnumake pkgs.python3 ]; };
      });
    };
}
