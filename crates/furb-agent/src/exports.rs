//! What the interpreter can ask of furb: the text of a module, the time and random numbers. It says who goes on, and has no other way out.

use serde_json::value::RawValue;
use std::{collections::{BTreeMap, HashMap}, sync::{Arc, OnceLock}};
use wasmtime::{Caller, Engine, Extern, Linker, ResourceLimiter, ensure, error::Context as _};

/// The text of each module by its name, after p for a package or m, as JSON in the file where it stands.
pub(crate) struct Library {
  text: &'static [u8],
  /// Read at the first module that a sandbox asks for: a snapshot holds those of the kernel, and to read all took a window 20 ms.
  modules: OnceLock<HashMap<&'static str, &'static RawValue>>,
}

impl Library {
  pub(crate) fn new(text: &'static [u8]) -> Self { Self { text, modules: OnceLock::new() } }

  fn get(&self, name: &str) -> serde_json::Result<Option<&'static RawValue>> {
    if self.modules.get().is_none() {
      let _first = self.modules.set(serde_json::from_slice(self.text)?);
    }
    Ok(self.modules.get().and_then(|all| all.get(name)).copied())
  }
}

pub(crate) struct Host {
  pub(crate) library: Arc<Library>,
  pub(crate) now: f64,
  /// The number of the agent, and the chance of this step.
  pub(crate) own: u64,
  pub(crate) chance: u64,
  /// The program that went on last in this step, also behind its turn.
  pub(crate) runs: String,
  /// Whether a program of this step heard that its memory is full.
  pub(crate) full: bool,
  /// What [`crate::Sandbox::lend`] gave for this step.
  pub(crate) lent: BTreeMap<String, String>,
}

/// A program has three quarters and hears `MemoryError` there. What furb needs behind it has the rest, and ends with its step where that is full.
/// `cut` is the engine as it packs all names for a new memory, and hears it too.
impl ResourceLimiter for Host {
  fn memory_growing(&mut self, _: usize, to: usize, _: Option<usize>) -> wasmtime::Result<bool> {
    if self.runs == "cut" {
      return Ok(to <= 1 << 30);
    }
    if !self.runs.is_empty() && to > 3 << 28 {
      self.full = true;
      return Ok(false);
    }
    ensure!(to <= 1 << 30, "its memory is full");
    Ok(true)
  }

  fn table_growing(&mut self, _: usize, _: usize, _: Option<usize>) -> wasmtime::Result<bool> { Ok(true) }
}

pub(crate) fn linker(engine: &Engine) -> wasmtime::Result<Linker<Host>> {
  let mut exports = Linker::new(engine);
  exports.func_wrap_async("furb", "library", |caller: Caller<'_, Host>, (name, size): (i32, i32)| Box::new(library(caller, name, size)))?;
  let wasi = "wasi_snapshot_preview1";
  exports.func_wrap(wasi, "clock_time_get", |mut caller: Caller<'_, Host>, _: i32, _: i64, at: i32| -> wasmtime::Result<i32> {
    let (place, host) = part(&mut caller, at, 8)?;
    #[expect(clippy::cast_possible_truncation, clippy::cast_sign_loss, reason = "a time after 1970 in nanoseconds fits until 2554")]
    place.copy_from_slice(&((host.now * 1e6) as u64 * 1000).to_le_bytes());
    Ok(0)
  })?;
  exports.func_wrap(wasi, "random_get", |mut caller: Caller<'_, Host>, at: i32, size: i32| -> wasmtime::Result<i32> {
    let (place, host) = part(&mut caller, at, size)?;
    for eight in place.chunks_mut(8) {
      eight.iter_mut().zip(draw(&mut host.chance).to_le_bytes()).for_each(|(to, byte)| *to = byte);
    }
    Ok(0)
  })?;
  Ok(exports)
}

fn part<'a>(caller: &'a mut Caller<'_, Host>, at: i32, size: i32) -> wasmtime::Result<(&'a mut [u8], &'a mut Host)> {
  let memory = caller.get_export("memory").and_then(Extern::into_memory).context("no memory")?;
  let (memory, host) = memory.data_and_store_mut(caller);
  let at = usize::try_from(at)?;
  Ok((memory.get_mut(at..at + usize::try_from(size)?).context("no such place")?, host))
}

/// The next number of an agent that its start alone decides (splitmix64).
fn draw(chance: &mut u64) -> u64 {
  *chance = chance.wrapping_add(0x9E37_79B9_7F4A_7C15);
  let one = (*chance ^ (*chance >> 30)).wrapping_mul(0xBF58_476D_1CE4_E5B9);
  let two = (one ^ (one >> 27)).wrapping_mul(0x94D0_49BB_1331_11EB);
  two ^ (two >> 31)
}

async fn library(mut caller: Caller<'_, Host>, name: i32, size: i32) -> wasmtime::Result<i32> {
  let (name, host) = part(&mut caller, name, size)?;
  let name = str::from_utf8(name)?;
  let text = if let Some(part) = name.strip_prefix(" part ") {
    host.lent.get(part).context("no such part")?.clone()
  } else if let Some(runs) = name.strip_prefix(' ') {
    runs.clone_into(&mut host.runs);
    return Ok(0);
  } else {
    let Some(text) = host.library.get(name)? else { return Ok(0) };
    serde_json::from_str(text.get())?
  };
  let size = i32::try_from(text.len())?;
  let room = caller.get_export("room").and_then(Extern::into_func).context("no room")?;
  let at = room.typed::<i32, i32>(&caller)?.call_async(&mut caller, size).await?;
  part(&mut caller, at, size)?.0.copy_from_slice(text.as_bytes());
  Ok(size)
}
