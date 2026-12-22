use furb_client::{held, ranked};

/// The rows of a list that a text finds, in the order that the client gives them.
fn found<'a>(query: &str, rows: &[&'a str]) -> Vec<&'a str> {
  ranked(query, rows.iter().copied()).iter().filter_map(|one| rows.get(one.at)).copied().collect()
}

#[test]
fn a_row_that_holds_the_words_as_they_stand_hides_each_row_that_only_spreads_their_letters() {
  let rows = ["measure the speed", "the seed of a chain", "seed the bench"];
  assert_eq!(found("SEED", &rows), ["the seed of a chain", "seed the bench"]);
  // Two words in any order, each as it stands.
  assert_eq!(found("chain seed", &rows), ["the seed of a chain"]);
}

#[test]
fn letters_that_lie_apart_find_a_row_only_when_no_row_holds_them_together() {
  let rows = ["compaction", "changes"];
  assert_eq!(found("cmpct", &rows), ["compaction"]);
  assert_eq!(held("cmpct", rows).len(), 0);
}

#[test]
fn an_empty_text_keeps_each_row_in_its_order_with_no_letter_lit() {
  let rows = ["b", "a"];
  let all = ranked("", rows);
  assert_eq!(all.iter().map(|one| (one.at, one.lit.len())).collect::<Vec<_>>(), [(0, 0), (1, 0)]);
}
