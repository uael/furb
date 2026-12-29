import Observation
import SwiftUI

nonisolated struct Project: Identifiable, Hashable, Sendable {
  struct Place: Identifiable, Hashable, Sendable { let id: String, deep: Int }
  let id, name, folder: String, shut: Bool, rows: [Place]
  init(_ said: Said) { id = said.key; name = said.name; folder = said.folder; shut = said.shut; rows = said["rows"].all.map { Place(id: $0[0].words, deep: $0[1].count) } }
}
nonisolated struct Session: Hashable, Sendable {
  let name, how, says: String, at: Double, more: [Piece], unread, pinned: Bool
  init(_ said: Said) { name = said.name; how = said.how; at = said.at; says = said.says; more = said.more; unread = said.unread; pinned = said.pinned }
}
nonisolated struct Head: Hashable, Sendable {
  let id, name, folder, model, effort: String, back, ahead: Bool, stands: [Piece], first: [Node]
  init(_ said: Said = Said(nil)) {
    id = said.id; name = said.name; folder = said.folder; model = said.model; effort = said.effort; back = said.back; ahead = said.ahead
    stands = .init(said["stands"]); first = said["first"].all.compactMap(Node.of)
  }
}
nonisolated struct Beside: Hashable, Sendable {
  struct Kind: Hashable, Sendable { let name: String, size: Double, look, says: String }
  let work, cost: Node?, used, of: Double, says: String, kinds: [Kind]
  init(_ said: Said = Said(nil)) { work = said.work; used = said.used; of = said.of; says = said.says; kinds = said["kinds"].all.map { Kind(name: $0[0].words, size: $0[1].number, look: $0[2].words, says: $0[3].words) }; cost = said.cost }
  var full: Double? { of > 0 && used > 0 ? used / of : nil }
}
nonisolated struct Account: Hashable, Sendable {
  struct Limit: Hashable, Sendable { let name: String, used: Double, until: Double }
  let name: String, own: Bool, limits: [Limit]
  init(_ said: Said) { name = said.name; own = said.own; limits = said["limits"].all.map { Limit(name: $0[0].words, used: min($0[1].number, 1), until: $0[2].number) } }
}
nonisolated struct Block: Identifiable, Hashable, Sendable { let id: String; var keys: [String] }
nonisolated struct Talk: Hashable, Sendable {
  struct Goes: Hashable, Sendable { var n = 0, key = "", how = "" }
  var rows: [String] = [], more = false, new = "", goes = Goes(), seeks = "", hit = "", nth = 0
  /// A block keeps its first row, so what comes in above moves the others whole.
  private(set) var blocks: [Block] = []
  init() {}
  mutating func parts(after was: Talk) {
    let begins = Set(was.blocks.map(\.id))
    for key in rows { if blocks.isEmpty || begins.contains(key) || blocks[blocks.count - 1].keys.count == 16 { blocks.append(Block(id: key, keys: [key])) } else { blocks[blocks.count - 1].keys.append(key) } }
  }
  init(_ said: Said) { rows = said.rows; more = said.more; new = said.new; goes = Goes(n: said["goes"][0].count, key: said["goes"][1].words, how: said["goes"][2].words); seeks = said.seeks; hit = said["hit"][0].words; nth = said["hit"][1].count }
}
nonisolated struct Card: Hashable, Sendable {
  struct Answer: Hashable, Sendable { let name, weighs: String, says: [Piece], shows: Node? }
  let key, from, who, final, waits: String, many, free, submits: Bool, ways: [Piece], tabs, asks: Node?, answers: [Answer]
  var lit: Int, ready: Bool, marked: Set<Int>
  /// Names what he marked, so nothing that comes in between changes it.
  var press: String { "submits \(key) " + (many ? marked.sorted() : [lit]).map { "\($0 + 1)" }.joined(separator: ",") }
  init(_ said: Said) {
    key = said.key; from = said.from; who = said.who; final = said.final; lit = said.lit; tabs = said.tabs; ways = said.ways
    many = said.many; free = said.free; ready = said.ready; submits = said.submits; waits = said.waits; asks = said.asks; marked = Set(said.marked as [Int])
    answers = said["answers"].all.map { Answer(name: $0.name, weighs: $0.weighs, says: $0.says, shows: $0.shows) }
  }
}
/// What calls for him: a question with the presses that answer it, or that all work ended, which comes from no session.
nonisolated struct Call: Hashable, Sendable {
  let id, from, who, says: String, free: Bool, answers: [[String]]
  init(_ said: Said) { from = said.from; who = said.who; says = said.says; id = from.isEmpty ? says : said.key; free = said.free; answers = said["answers"].all.map { [$0[0].words, $0[1].words] } }
}
nonisolated struct Item: Identifiable, Hashable, Sendable {
  var id: String { name.isEmpty ? "\n" + left.text : name }  // by its place alone, a row that a search moved would never change again
  let name, says, about, picked: String, left, right, picks, ways: [Piece], on: Bool?
  init(_ said: Said) {
    let (near, far) = [Piece](said[1]).sides; left = near
    name = said[0].words; right = (far + [Piece](said[2]).filter { !$0.text.contains(/⌃|\bf\d/) }).trimmed; says = said[3].words
    let app = said[4]; about = app.about; picks = app.picks; picked = app.picked; ways = app.ways; on = app["on"].stands ? app.on : nil
  }
}
nonisolated struct Sect: Hashable, Sendable {
  let head: Node?, rows: [Node]
  init(_ said: Said) { head = Node(said[0]); rows = Node.merged(said[1].all.compactMap { Node($0) }) }
}
/// What lies over the talk or stands in its place: a list, a menu, a page or some rows.
nonisolated struct Over: Hashable, Sendable {
  struct Key: Hashable, Sendable { let key, does: String }
  struct Asked: Hashable, Sendable { let says, text: String, those: [String], pick: Int, hidden: Bool }
  struct Led: Hashable, Sendable { let at: Double, key: String }
  struct Choice: Hashable, Sendable { let says: String, can: Bool }
  let sections: [String], goes: Led, beside, writes: Bool
  let id, name: String, room: Bool, keys: [Key], those: [Choice]?, sought, hint, empty, at: String, counts, head: [Piece], under, body: Node?, field: Asked?, list: Bool, finds: [String]?
  init(_ id: String, _ said: Said) {
    sections = said.sections; goes = Led(at: said["goes"][0].number, key: said["goes"][1].words); beside = said.beside; writes = said.writes
    self.id = id; name = said.name; room = said.room; keys = said["keys"].all.map { Key(key: $0[0].words, does: $0[1].words) }
    those = said["those"].stands ? said["those"].all.map { Choice(says: $0[0].words, can: $0[1].yes) } : nil; list = said["sought"].stands
    sought = said.sought; hint = said.hint; empty = said.empty; at = said.at; counts = said.counts; head = [Piece](said["head"]).trimmed; under = said.under; body = said.body
    finds = said["finds"].stands ? said.finds : nil
    let f = said["field"]; field = f.stands ? Asked(says: f.says, text: f.text, those: f.those, pick: f.pick, hidden: f.hidden) : nil
  }
}
nonisolated struct Draft: Hashable, Sendable {
  struct Name: Hashable, Sendable { let name, what, beside: String, shown: [Piece] }
  /// `turn` says from which text of furb it was written on: furb puts in what changed there. The field gives its own, since this page can be ahead of it.
  var n = 0, turn = 0, text = "", at = 0, things: [Piece] = [], python = false, hint = "", does = "", names: [Name] = [], lit = -1
  init() {}
  init(_ said: Said) {
    n = said.n; turn = said.turn; text = said.text; at = said.at; things = said["things"].all.map { Piece($0[1].words, $0[0].words) }; python = said.python; hint = said.hint
    does = said.does; names = said["names"].all.map { Name(name: $0[0].words, what: $0[1].words, beside: $0[3].words, shown: .init($0[2])) }; lit = said.lit
  }
}

/// One part of a line, read on the thread that reads lines, and what it then sets in the page.
nonisolated struct Part: Sendable {
  let word, name: String, sets: @MainActor @Sendable (Page) -> Void
  init?(_ key: String, _ said: Said) {
    word = String(key.prefix { $0 != " " })
    let id = String(key.dropFirst(word.count + 1)), all = said.all
    name = word == "head" ? said["id"].words : id
    switch word {
    case "side": let all = all.map(Project.init); sets = { $0.projects = all }
    case "calls": let all = all.map(Call.init); sets = { $0.calls = all }
    case "session": let one = said.stands ? Session(said) : nil; sets = { $0.sessions.puts(one, id) }
    case "head": let one = Head(said); sets = { if $0.head != one { $0.head = one } }
    case "heard": let n = said.count; sets = { page in DispatchQueue.main.async { page.heard(n) } }
    case "beside": let one = Beside(said); sets = { $0.beside = one }
    case "accounts": let all = all.map(Account.init); sets = { $0.accounts = all }
    case "notices": let all = all.map { [Piece($0)] }; sets = { $0.notices = all }
    case "newer": let one = [Piece](said); sets = { $0.newer = one }
    case "talk": let one = Talk(said); sets = { $0.takes(one) }
    case "row": let one: Node?? = said.stands ? .some(Node.of(said)) : nil; sets = { $0.rows.puts(one, id) }
    case "card": let one = said.stands ? Card(said) : nil; sets = { $0.takes(one) }
    case "answered": let one = said.stands ? [Piece(said.who, "bold"), Piece(" answered first: ", "dim"), Piece(said.says)] : []; sets = { $0.answered = one }
    case "view":
      let one = said.stands ? Over(id, said) : nil
      sets = { page in if let at = page.over.firstIndex(where: { $0.id == id }) { page.over.replaceSubrange(at...at, with: one.map { [$0] } ?? []) } else if let one { page.over.append(one) } }
    case "section": let one = said.stands ? Sect(said) : nil; sets = { $0.sections.puts(one, id) }
    case "image": let bytes = Data(base64Encoded: said.words); sets = { $0.images[id] = bytes.flatMap(Image.of) }
    case "rows": let all = all.map(Item.init); sets = { $0.lists[id] = all }
    case "draft": let one = Draft(said); sets = { $0.takes(one) }
    default: return nil
    }
  }
}
nonisolated enum Act: Sendable {
  case form(Int), parts([Part]), copy(String), opens(String), leads(String), leaves(String), ended(String)
  init?(line: Data) {
    let said = Said(try? JSONSerialization.jsonObject(with: line)), act = said["act"]
    if said["form"].stands { self = .form(said.form) }
    else if let parts = act["parts"].it as? [String: Any] { self = .parts(parts.compactMap { Part($0, Said($1)) }) }
    else if act["copy"].stands { self = .copy(Data(base64Encoded: act.copy).map { String(decoding: $0, as: UTF8.self) } ?? "") }
    else if act["opens"].stands { self = .opens(act.opens) }
    else if said["opens"].stands { self = .leads(said.opens) }
    else if act["leaves"].stands { self = .leaves(act.leaves) }
    else { return nil }
  }
}

@Observable final class Box<One> { var it: One; init(_ it: One) { self.it = it } }
extension Dictionary where Key == String {
  mutating func puts<One>(_ one: One?, _ name: String) where Value == Box<One> { if let one, let box = self[name] { box.it = one } else { self[name] = one.map { Box($0) } } }
}

/// Each row of the talk and each session has a box of its own, so a change draws that one alone.
@Observable final class Page {
  @ObservationIgnored static weak var front: Page?
  var projects: [Project] = []
  var head = Head()
  var beside = Beside()
  var accounts: [Account] = []
  var notices: [[Piece]] = []
  var newer: [Piece] = []
  var talk = Talk()
  var card: Card?
  var answered: [Piece] = []
  var over: [Over] = []
  var lists: [String: [Item]] = [:]
  var draft = Draft()
  var ended: String?
  @ObservationIgnored fileprivate(set) var rows: [String: Box<Node?>] = [:]
  @ObservationIgnored fileprivate(set) var sections: [String: Box<Sect>] = [:]
  fileprivate(set) var images: [String: Image] = [:]
  @ObservationIgnored fileprivate(set) var sessions: [String: Box<Session>] = [:]
  @ObservationIgnored var sends: ((Data) -> Void)?
  @ObservationIgnored var opened: ((String) -> Void)?
  /// An address that furb opened on another machine, for him to see here.
  @ObservationIgnored var leads: ((URL) -> Void)?
  var calls: [Call] = [] { didSet { Page.called?() } }
  @ObservationIgnored static var called: (() -> Void)?
  @ObservationIgnored var closes: (() -> Void)?
  static let all = NSHashTable<Page>.weakObjects()
  #if os(macOS)
  @ObservationIgnored weak var window: NSWindow?
  #endif
  @ObservationIgnored private(set) lazy var reads = Reads(self)
  /// Nothing while he reads the end, else whether more came there since.
  var below: Bool?
  init() { Page.all.add(self) }
  /// A newer furb took the place of the one before it, and tells all anew.
  @ObservationIgnored private var anew = false
  @ObservationIgnored private var late: [Part] = []
  /// What stood in the talk before a newer furb came, which gets its rows a few at a time: they stay until it has them. And where that one leads first, which is no act of his.
  @ObservationIgnored private var older: (rows: [String], goes: Talk.Goes, first: Talk.Goes?)?
  @ObservationIgnored private var marked: Card?
  /// How often he changed the draft. It counts before the change, since SwiftUI can draw in the middle of one.
  @ObservationIgnored private(set) var wrote = 0
  /// What he sent, until furb has heard it. What he writes meanwhile waits here, since furb can give it back, as an unknown command.
  private(set) var leaves: Draft?
  /// That furb has not heard his last press, and what is done once it has.
  private(set) var behind = false
  @ObservationIgnored var settled: (() -> Void)?
  /// What a newer furb hears before the draft that he wrote.
  @ObservationIgnored var fresh: (() -> Void)?
  @ObservationIgnored var takesKeys: (() -> Void)?
  /// The place of what he seeks and looks at, once its words stand on the screen.
  @ObservationIgnored var shows: (() -> Bool)?
  /// The same of a line that a view marks.
  @ObservationIgnored var lit: (() -> Bool?)?
  @ObservationIgnored var takesFind: (() -> Void)?
  var finds: Over? { over.last { $0.finds != nil } }
  var pane: Over? { over.last { $0.beside } }
  /// Gives the keys to a view, or to where he writes, where both stand beside each other.
  @ObservationIgnored var held: String?
  var drops = false
  func holds(_ id: String?) { held = id; if let id = id ?? (pane != nil || finds != nil ? "Input" : nil) { says("holds", id) } }
  func brings(_ files: [String]) { holds(nil); says("paste", files.map { $0.replacing(/[\s'"\\]/) { "\\" + $0.output } }.joined(separator: " ")) }
  func presses(_ name: String, in place: String?) { if place != nil { holds(place) }; says("click", name) }
  /// A press on an answer, which shows at once, over a line that is away too. One that only marks he still sends.
  func answers(_ n: Int) {
    guard var one = card else { return }
    if one.many { one.marked.formSymmetricDifference([n]); one.ready = !one.marked.isEmpty } else { one.lit = n; one.ready = true }
    card = one
    let press = "answer \(one.key) \(n + 1)"
    if one.submits { tells(["click", press]) } else { says("click", press) }
  }
  func seeks(older: Bool) { if let finds { says("holds", finds.id); says("key", older ? "enter" : "shift+enter") } }

  func says(_ words: Any...) { tells(words); if let what = words[0] as? String, what == "click" || what == "spans" { waits() } }
  private func tells(_ words: [Any]) {
    // With no furb behind it enter or a press begins one, whoever has the keys.
    if ended != nil { if words.first as? String == "click" || words as? [String] == ["key", "enter"] { again?() }; return }
    if var line = try? JSONSerialization.data(withJSONObject: words) { line.append(10); sends?(line) }
  }
  /// How often he pressed something. What he strikes next waits until the field that this opens has the keys, for a second at most.
  /// It begins at the time of now, since the window that a phone had before still tells its own.
  @ObservationIgnored private var pressed = Int(Date.now.timeIntervalSince1970)
  @ObservationIgnored var holdsKeys = false
  @ObservationIgnored var letsKeys: (() -> Void)?
  @ObservationIgnored var again: (() -> Void)?
  func waits() {
    pressed += 1; behind = true; holdsKeys = true; tells(["heard", pressed])
    Task { [n = pressed] in try? await Task.sleep(for: .seconds(1)); if n == pressed { lets() } }
  }
  func lets() { if holdsKeys { holdsKeys = false; letsKeys?() } }
  fileprivate func heard(_ n: Int) {
    if n != pressed { return }
    behind = false
    if let one = leaves { leaves = nil; if one.n < draft.n { drafts() } }
    if !over.contains(where: { $0.list || $0.writes }) { lets() }
    settled?()
  }
  func writes(_ text: String, _ at: Int, _ turn: Int? = nil) { wrote += 1; draft.turn = turn ?? draft.turn; draft.text = text; draft.at = at; draft.n = wrote; if leaves == nil { drafts() } }
  private func drafts() { says("draft", draft.text, draft.at, draft.n, draft.turn) }
  func leave() { leaves = draft; says("key", "enter"); waits() }

  func hears(_ act: Act) {
    switch act {
    case .parts(let parts):
      late += parts
      // The page before it stays until the session of a newer furb stands, for a second at most.
      if anew, !head.id.isEmpty, !late.contains(where: { $0.word == "head" && !$0.name.isEmpty }) { Task { try? await Task.sleep(for: .seconds(1)); if anew { comes() } } } else { comes() }
    case .form(let form):
      if form != 2 { ended = "This app and your furb are not of one age. Open the app again, and bring furb up to date by: furb update" }
      anew = true; late = []
      if !talk.rows.isEmpty { says("older", "\(talk.rows.count)") }
    case .copy(let words): copies(words)
    case .opens(let id): opened?(id)
    case .leads(let to): URL(string: to).map { leads?($0) }
    case .ended(let why): if why.isEmpty { closes?() } else { ended = why }
    case .leaves(let words): copies(words); notices.append([Piece("What you wrote could not be kept, so it stands in your clipboard", "warn")])
    }
  }
  /// It counts on from what a window of before heard. What he wrote since stays, without what he sent.
  fileprivate func takes(_ one: Draft) {
    let mine = draft, was = one.text.isEmpty && one.n == leaves?.n ? leaves : nil
    var new = one
    if one.n < mine.n {
      let rest = was.flatMap { mine.text.hasPrefix($0.text) ? String(mine.text.dropFirst($0.text.count).drop(while: \.isWhitespace)) : nil } ?? mine.text
      new.text = rest; new.at = max(0, mine.at - mine.text.unicodeScalars.count + rest.unicodeScalars.count); new.n = mine.n; if was == nil { new.turn = mine.turn }
    }
    wrote = new.n; draft = new
    if was != nil { leaves = nil; if one.n < mine.n { drafts() } }
  }
  /// A newer furb knows nothing of what he marked before it came, so it hears that once more.
  fileprivate func takes(_ new: Card?) {
    card = new
    guard let was = marked, let new, new.submits, was.key == new.key else { return }
    marked = nil
    for n in new.many ? was.marked.symmetricDifference(new.marked).sorted() : was.lit < 0 || was.lit == new.lit ? [] : [was.lit] { answers(n) }
  }
  fileprivate func takes(_ new: Talk) {
    let was = talk
    var one = new
    if let old = older {
      if old.first == nil { older!.first = one.goes }
      if one.goes == older!.first { one.goes = old.goes } else { one.goes.n += old.goes.n }
      // The first rows of what is here so far can be parts of what stood there whole.
      let had = Set(old.rows)
      if let n = one.rows.firstIndex(where: had.contains), let at = old.rows.firstIndex(of: one.rows[n]) { if at > n { one.rows.replaceSubrange(..<n, with: old.rows[..<at]); one.more = true } else { older!.rows = [] } }
    }
    talk = one; talk.parts(after: was)
  }
  private func comes() {
    let parts = late, again = anew
    late = []; anew = false
    if again {
      let stay = Set(parts.filter { ["row", "session"].contains($0.word) }.map(\.name)), stood = talk.rows
      if !stood.isEmpty { older = (stood, talk.goes, nil) }
      rows = rows.filter { stay.contains($0.key) || stood.contains($0.key) }; sessions = sessions.filter { stay.contains($0.key) }; over = []; sections = [:]; lists = [:]; marked = card; card = nil; answered = []
    }
    // What has a name before what names it, since SwiftUI can draw in between.
    for one in parts.sorted(by: { $0.name > $1.name }) { one.sets(self) }
    if again { fresh?(); if wrote > 0 { drafts() }; if behind { waits() } }
  }
}
#if TRY
/// Draws in the middle of each change of the draft, as a slow machine.
func draws(_ page: Page, _ view: Seen) { withObservationTracking { _ = page.draft } onChange: { MainActor.assumeIsolated { view.settles(); draws(page, view) } } }
#endif
