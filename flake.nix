{
  description = "Python and SuperCollider development environment";

  inputs.nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";

  outputs = { self, nixpkgs }:
    let
      system = "x86_64-linux";
      pkgs = nixpkgs.legacyPackages.${system};

      supercollider = pkgs.symlinkJoin {
        name = "supercollider-pw-jack";
        paths = [ pkgs.supercollider ];
        nativeBuildInputs = [ pkgs.makeWrapper ];

        postBuild = ''
          for b in sclang scsynth scide; do
            if [ -e $out/bin/$b ]; then
              rm $out/bin/$b
              makeWrapper ${pkgs.pipewire.jack}/bin/pw-jack $out/bin/$b \
                --add-flags ${pkgs.supercollider}/bin/$b
            fi
          done
        '';
      };

    in {
      devShells.${system}.default = pkgs.mkShell {
        packages = with pkgs; [
          uv
          supercollider
        ];
      };
    };
}
