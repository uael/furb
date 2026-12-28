# What each play of an install shares, as try.sh. It names $root, $at and his(), which runs what a person types.
wants() { said=$(his "$1" || :); case $said in *"$2"*) echo "holds: $3" ;; *) echo "RED: $3. Wanted '$2' and got: $said"; exit 1 ;; esac; }
case $(uname -sm) in "Darwin arm64") target=aarch64-apple-darwin ;; *) target=$(uname -m | sed 's/arm64/aarch64/')-unknown-linux-musl ;; esac
parts() {  # of the furb that was built last
  mkdir -p "$at/parts/$target/interpreter"; cp "${FURB_PLAYED:-$root/target/debug/furb}" "$at/parts/$target/furb"
  cp "$root"/interpreter/*.*wasm "$root/interpreter/library.json" "$at/parts/$target/interpreter"
}
