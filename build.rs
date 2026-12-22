//! The build: the contract is read here, and every verb of it becomes a method of the engine and of
//! each door.
//!
//! [`verbs`] reads the contract `src/furb/engine.pyi` and writes the methods of the engine, the
//! structs of the defaults of its verbs, the methods of each door, and the constants. [`minify`]
//! reads the engine `src/furb/engine.py` and writes its minified text, which is the system prompt
//! of every model. The revision of monty that `Cargo.toml` pins, or its version in a packed crate,
//! becomes the name of the Monty of the build, which each record names.
#![expect(
  clippy::expect_used,
  reason = "a build script fails the build by a panic, as cargo reports it"
)]

use std::{env, fs, path::Path};

/// Writes a formatted line to a `String`, which cannot fail.
macro_rules! out {
  ($to:expr, $($say:tt)*) => {{
    use ::std::fmt::Write as _;
    writeln!($to, $($say)*).unwrap_or_default()
  }};
}

#[path = "src/minify.rs"]
mod minify;
#[path = "build/verbs.rs"]
mod verbs;

fn main() {
  // napi writes the declarations of the package as the macros of this crate run, so it builds
  // the crate again when the folder of the declarations or its mark for this crate changes.
  #[cfg(feature = "typescript")]
  for name in ["NAPI_TYPE_DEF_TMP_FOLDER", "NAPI_FORCE_BUILD_FURB"] {
    println!("cargo::rerun-if-env-changed={name}");
  }
  println!("cargo::rerun-if-changed=src/furb/engine.pyi");
  println!("cargo::rerun-if-changed=src/furb/engine.py");
  println!("cargo::rerun-if-changed=Cargo.toml");
  let manifest = fs::read_to_string("Cargo.toml").expect("the manifest is beside the build");
  let monty = pinned(&manifest).expect("Cargo.toml pins a Monty");
  println!("cargo::rustc-env=FURB_MONTY={monty}");
  let source =
    fs::read_to_string("src/furb/engine.pyi").expect("the contract is beside the engine");
  let all = verbs::verbs(&source);
  let out = env::var("OUT_DIR").expect("cargo gives the build a directory");
  let written = |name: &str, text: String| {
    fs::write(Path::new(&out).join(name), text).expect("the build writes");
  };
  written("constants.rs", verbs::constants(&source));
  written("methods.rs", verbs::methods(&all));
  written("verbs.rs", verbs::structs(&all));
  written("ts.rs", verbs::scripted(&all));
  written("py.rs", verbs::pythonic(&all));
  let engine = fs::read_to_string("src/furb/engine.py").expect("the engine is beside the contract");
  written(
    "system.py",
    minify::minified(&engine).expect("the minified engine is the program on disk"),
  );
}

/// The Monty that a manifest pins: the revision on the one line of that dependency, or its version
/// in the manifest that cargo writes into a packed crate, which keeps no revision.
fn pinned(manifest: &str) -> Option<&str> {
  let (from, key) = match manifest.split_once("\nmonty = ") {
    Some((_, line)) => (line.lines().next()?, "rev = \""),
    None => (manifest.split_once("\n[dependencies.monty]\n")?.1, "version = \""),
  };
  from.split_once(key)?.1.split_once('"').map(|(pin, _)| pin)
}
