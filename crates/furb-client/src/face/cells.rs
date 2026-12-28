//! cells: how wide cells are, which of them show nothing, and what is seen of a row where several lie over each other.
use super::{CLUSTERS, Cell, GAP, Page, SPACE, Signs};

pub(super) fn line(page: &Page<'_>, y: usize, to: &mut Vec<Cell>) {
  to.clear();
  for row in page.rows.iter().filter(|row| row.y == y) {
    let over = page.cells.get(row.from..row.to).unwrap_or_default();
    let [(from, before), (end, short)] = [row.x, row.x + span(over)].map(|x| (clip(to, x).len(), x - span(clip(to, x))));
    let gap = |at: usize, wide: usize| to.get(at).filter(|_| wide > 0).map(|cell| Cell { glyph: GAP, wide: u16::try_from(wide).unwrap_or(u16::MAX), ..*cell });
    let behind = to.get(end).filter(|_| short > 0).map_or(0, |cell| usize::from(cell.wide) - short);
    let (before, behind) = (gap(from, before), gap(end, behind));
    to.splice(from..(end + usize::from(short > 0)).min(to.len()), before.into_iter().chain(over.iter().copied()).chain(behind));
  }
}

pub(crate) fn blank(cell: &Cell) -> bool {
  matches!(cell.glyph, SPACE | GAP)
}

pub(crate) fn span(line: &[Cell]) -> usize {
  line.iter().map(|cell| usize::from(cell.wide)).sum()
}

pub(crate) fn clip(line: &[Cell], wide: usize) -> &[Cell] {
  let mut used = 0;
  let end = line.iter().position(|cell| {
    used += usize::from(cell.wide);
    used > wide
  });
  line.get(..end.unwrap_or(line.len())).unwrap_or_default()
}

pub(super) fn put(signs: &Signs, to: &mut String, glyph: u32) {
  match glyph.checked_sub(CLUSTERS) {
    Some(at) => to.push_str(usize::try_from(at).ok().and_then(|at| signs.get_index(at)).map_or(" ", |sign| sign)),
    None => to.push(char::from_u32(glyph).filter(|_| glyph != GAP).unwrap_or(' ')),
  }
}
