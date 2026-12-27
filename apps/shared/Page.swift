import Observation
import SwiftUI

nonisolated struct Project: Identifiable, Hashable, Sendable {
  struct Place: Identifiable, Hashable, Sendable { let id: String, deep: Int }
  let id, name, folder: String, shut: Bool, rows: [Place]
  init(_ said: Said) { id = said["key"].words; name = said["name"].words; folder = said["folder"].words; shut = said["shut"].yes; rows = said["rows"].all.map { Place(id: $0[0].words, deep: $0[1].count) } }
}
nonisolated struct Session: Hashable, Sendable {
  var name = "", how = "", at = 0.0, says = "", more: [Piece] = [], unread = false, pinned = false
  init(_ said: Said) { name = said["name"].words; how = said["how"].words; at = said["at"].number; says = said["says"].words; more = .init(said["more"]); unread = said["unread"].yes; pinned = said["pinned"].yes }
}
nonisolated struct Head: Hashable, Sendable {
  var id = "", name = "", folder = "", machine = "", model = "", effort = "", back = false, ahead = false, gone = false, stands: [Piece] = [], first: [Node] = []
  init() {}
  init(_ said: Said) {
    id = said["id"].words; name = said["name"].words; folder = said["folder"].words; machine = said["machine"].words; model = said["model"].words; effort = said["effort"].words; back = said["back"].yes; ahead = said["ahead"].yes; gone = said["gone"].yes
    stands = .init(said["stands"]); first = said["first"].all.compactMap(Node.of)
  }
}
/// What stands beside the talk: what kits say of the work, and what fills the context of the session.
nonisolated struct Beside: Hashable, Sendable {
  struct Kind: Hashable, Sendable { let name: String, size: Double, look: String }
  var work: Node?, used = 0.0, of = 0.0, kinds: [Kind] = [], cost: Node?
  init() {}
  init(_ said: Said) { work = Node.of(said["work"]); used = said["used"].number; of = said["of"].number; kinds = said["kinds"].all.map { Kind(name: $0[0].words, size: $0[1].number, look: $0[2].words) }; cost = Node.of(said["cost"]) }
  /// How much of it is used, from 0 to 1.
  var full: Double? { of > 0 && used > 0 ? used / of : nil }
}
nonisolated struct Account: Hashable, Sendable {
  struct Limit: Hashable, Sendable { let name: String, used: Double, until: Double }
  let name: String, own: Bool, limits: [Limit]
  init(_ said: Said) { name = said["name"].words; own = said["own"].yes; limits = said["limits"].all.map { Limit(name: $0[0].words, used: min($0[1].number, 1), until: $0[2].number) } }
}
nonisolated struct Block: Identifiable, Hashable, Sendable { let id: String; var keys: [String] }
nonisolated struct Talk: Hashable, Sendable {
  struct Goes: Hashable, Sendable { var n = 0, key = "", how = "" }
  var rows: [String] = [], more = false, new = "", comes = true, goes = Goes(), seeks = "", hit = "", nth = 0
  /// The rows in blocks of a few. The first row of a block stays that, so what comes in above makes blocks of its own and moves the others whole.
  private(set) var blocks: [Block] = []
  init() {}
  mutating func parts(after was: Talk) {
    let begins = Set(was.blocks.map(\.id))
    for key in rows { if blocks.isEmpty || begins.contains(key) || blocks[blocks.count - 1].keys.count == 16 { blocks.append(Block(id: key, keys: [key])) } else { blocks[blocks.count - 1].keys.append(key) } }
  }
  init(_ said: Said) { rows = said["rows"].all.map(\.words); more = said["more"].yes; new = said["new"].words; comes = said["comes"].yes; goes = Goes(n: said["goes"][0].count, key: said["goes"][1].words, how: said["goes"][2].words); seeks = said["seeks"].words; hit = said["hit"][0].words; nth = said["hit"][1].count }
}
nonisolated struct Card: Hashable, Sendable {
  struct Answer: Hashable, Sendable { let name: String, says: [Piece], shows: Node? }
  let key, from, who, final, kind: String, count, lit: Int, many, free, ready, submits: Bool, waits: [Piece], asks: Node?, marked: Set<Int>, answers: [Answer]
  init(_ said: Said) {
    key = said["key"].words; from = said["from"].words; who = said["who"].words; final = said["final"].words; kind = said["kind"].words; count = said["count"].count; lit = said["lit"].count
    many = said["many"].yes; free = said["free"].yes; ready = said["ready"].yes; submits = said["submits"].yes; waits = .init(said["waits"]); asks = Node.of(said["asks"]); marked = Set(said["marked"].all.map(\.count))
    answers = said["answers"].all.map { Answer(name: $0["name"].words, says: .init($0["says"]), shows: $0["shows"].stands ? Node.of($0["shows"]) : nil) }
  }
}
nonisolated struct Item: Hashable, Sendable {
  let name, says: String, left, right: [Piece]
  init(_ said: Said) { name = said[0].words; left = .init(said[1]); right = .init(said[2]); says = said[3].words }
}
/// A part of a view: what stays at the top while its rows pass, and these.
nonisolated struct Sect: Hashable, Sendable {
  let head: Node?, rows: [Node]
  init(_ said: Said) { head = Node(said[0]); rows = Node.merged(said[1].all.compactMap { Node($0) }) }
}
/// What lies over the talk or stands in its place: a list, a menu, a page or some rows.
nonisolated struct Over: Hashable, Sendable {
  struct Key: Hashable, Sendable { let key, does: String }
  struct Asked: Hashable, Sendable { let says, text: String, those: [String], pick: Int, hidden: Bool }
  struct Led: Hashable, Sendable { let at: Double, key: String }
  let sections: [String], goes: Led, beside, writes: Bool
  let id, name: String, lies, room: Bool, keys: [Key], those: [(String, Bool)]?, sought, hint, empty, at: String, counts, head: [Piece], under, body: Node?, field: Asked?, list: Bool, finds: [String]?
  init(_ id: String, _ said: Said) {
    sections = said["sections"].all.map(\.words); goes = Led(at: said["goes"][0].number, key: said["goes"][1].words); beside = said["beside"].yes; writes = said["writes"].yes
    self.id = id; name = said["name"].words; lies = said["lies"].yes; room = said["room"].yes; keys = said["keys"].all.map { Key(key: $0[0].words, does: $0[1].words) }
    those = said["those"].stands ? said["those"].all.map { ($0[0].words, $0[1].yes) } : nil; list = said["sought"].stands
    sought = said["sought"].words; hint = said["hint"].words; empty = said["empty"].words; at = said["at"].words; counts = .init(said["counts"]); head = [Piece](said["head"]).trimmed; under = Node.of(said["under"]); body = said["body"].stands ? Node.of(said["body"]) : nil
    finds = said["finds"].stands ? said["finds"].all.map(\.words) : nil
    let f = said["field"]; field = f.stands ? Asked(says: f["says"].words, text: f["text"].words, those: f["those"].all.map(\.words), pick: f["pick"].count, hidden: f["hidden"].yes) : nil
  }
  static func == (one: Over, other: Over) -> Bool { one.id == other.id && one.sections == other.sections && one.goes == other.goes && one.writes == other.writes && one.name == other.name && one.keys == other.keys && one.sought == other.sought && one.at == other.at && one.counts == other.counts && one.head == other.head && one.under == other.under && one.body == other.body && one.field == other.field && one.empty == other.empty && one.finds == other.finds && one.those?.map(\.0) == other.those?.map(\.0) }
  func hash(into all: inout Hasher) { all.combine(id) }
}
nonisolated struct Draft: Hashable, Sendable {
  struct Name: Hashable, Sendable { let name, what: String }
  var n = 0, text = "", at = 0, things: [Piece] = [], python = false, hint = "", does = "", to = "", names: [Name] = [], lit = -1
  init() {}
  init(_ said: Said) {
    n = said["n"].count; text = said["text"].words; at = said["at"].count; things = said["things"].all.map { Piece($0[1].words, $0[0].words) }; python = said["python"].yes; hint = said["hint"].words
    does = said["does"].words; to = said["to"].words; names = said["names"].all.map { Name(name: $0[0].words, what: $0[1].words) }; lit = said["lit"].count
  }
}

nonisolated enum Part: Sendable {
  case side([Project]), session(String, Session?), head(Head), heard(Int), beside(Beside), accounts([Account]), notices([[Piece]]), talk(Talk), row(String, Node?), gone(String), card(Card?), answered([Piece]), over(String, Over?), section(String, Sect?), image(String, Data?), list(String, [Item]), draft(Draft)
  init?(_ key: String, _ said: Said) {
    let word = key.prefix { $0 != " " }, rest = String(key.dropFirst(word.count + 1))
    switch word {
    case "side": self = .side(said.all.map(Project.init))
    case "session": self = .session(rest, said.stands ? Session(said) : nil)
    case "head": self = .head(Head(said))
    case "heard": self = .heard(said.count)
    case "beside": self = .beside(Beside(said))
    case "accounts": self = .accounts(said.all.map(Account.init))
    case "notices": self = .notices(said.all.map { [Piece($0)] })
    case "talk": self = .talk(Talk(said))
    case "row": self = said.stands ? .row(rest, Node.of(said)) : .gone(rest)
    case "card": self = .card(said.stands ? Card(said) : nil)
    case "answered": self = .answered(said.stands ? [Piece(said["who"].words, "bold"), Piece(" answered first: ", "dim"), Piece(said["says"].words)] : [])
    case "view": self = .over(rest, said.stands ? Over(rest, said) : nil)
    case "section": self = .section(rest, said.stands ? Sect(said) : nil)
    case "image": self = .image(rest, Data(base64Encoded: said.words))
    case "rows": self = .list(rest, said.all.map(Item.init))
    case "draft": self = .draft(Draft(said))
    default: return nil
    }
  }
}
nonisolated enum Act: Sendable {
  case form(Int), parts([Part]), copy(String), notify(String), opens(String), leaves(String), status(String, String), ended(String)
  init?(line: Data) {
    let said = Said(try? JSONSerialization.jsonObject(with: line)), act = said["act"]
    if said["form"].stands { self = .form(said["form"].count) }
    else if let parts = act["parts"].it as? [String: Any] { self = .parts(parts.compactMap { Part($0, Said($1)) }) }
    else if act["copy"].stands { self = .copy(Data(base64Encoded: act["copy"].words).map { String(decoding: $0, as: UTF8.self) } ?? "") }
    else if act["notify"].stands { self = .notify(act["notify"].words) }
    else if act["opens"].stands { self = .opens(act["opens"].words) }
    else if act["leaves"].stands { self = .leaves(act["leaves"].words) }
    else if act["status"].stands { self = .status(act["status"][0].words, act["status"][1].words) }
    else { return nil }
  }
}

@Observable final class Box<One> { var it: One; init(_ it: One) { self.it = it } }

/// What stands in one window. Each row of the talk and each session has a box of its own, so a change draws that one alone.
@Observable final class Page {
  /// The one in front, to which the menus speak.
  @ObservationIgnored static weak var front: Page?
  var projects: [Project] = []
  var head = Head()
  var beside = Beside()
  var accounts: [Account] = []
  var notices: [[Piece]] = []
  var talk = Talk()
  var card: Card?
  var answered: [Piece] = []
  var over: [Over] = []
  var lists: [String: [Item]] = [:]
  var draft = Draft()
  var ended: String?
  @ObservationIgnored private(set) var rows: [String: Box<Node?>] = [:]
  @ObservationIgnored private(set) var sections: [String: Box<Sect?>] = [:]
  private(set) var images: [String: Image] = [:]
  @ObservationIgnored private(set) var sessions: [String: Box<Session>] = [:]
  @ObservationIgnored var sends: ((Data) -> Void)?
  @ObservationIgnored var opened: ((String) -> Void)?
  @ObservationIgnored var calls: ((String) -> Void)?
  @ObservationIgnored var closes: (() -> Void)?
  static let all = NSHashTable<Page>.weakObjects()
  #if os(macOS)
  @ObservationIgnored weak var window: NSWindow?
  #endif
  init() { Page.all.add(self) }
  /// A newer furb took the place of the one before it, and tells all anew.
  @ObservationIgnored private var anew = false
  @ObservationIgnored private var late: [Part] = []
  /// What stood in the talk before a newer furb came, which gets its rows a few at a time: they stay until it has them. And where that one leads first, which is no act of his.
  @ObservationIgnored private var older: (rows: [String], goes: Talk.Goes, first: Talk.Goes?)?
  @ObservationIgnored private var kept: (String, Int)?
  /// How often he wrote. A draft that came back for an older one says nothing about what stands in the field now.
  @ObservationIgnored private(set) var wrote = 0
  /// Where what a person types goes when nothing else has the keys.
  @ObservationIgnored var takesKeys: (() -> Void)?
  /// The place of what he seeks and looks at, once its words stand on the screen.
  @ObservationIgnored var shows: (() -> Bool)?
  /// The same of the line that a view marks, or nothing when none is.
  @ObservationIgnored var lit: (() -> Bool?)?
  @ObservationIgnored var takesFind: (() -> Void)?
  var finds: Over? { over.last { $0.finds != nil } }
  var pane: Over? { over.last { $0.beside } }
  /// Gives the keys to a view, or to where he writes, where both stand beside each other.
  @ObservationIgnored var held: String?
  var drops = false
  func holds(_ id: String?) { held = id; if let id = id ?? (pane != nil || finds != nil ? "Input" : nil) { says("holds", id) } }
  /// Files that he dropped, pasted or chose, each as a thing of its own in his draft.
  func brings(_ files: [String]) { holds(nil); says("paste", files.map { $0.replacing(/[\s'"\\]/) { "\\" + $0.output } }.joined(separator: " ")) }
  func presses(_ name: String, in place: String?) { if place != nil { holds(place) }; says("click", name) }
  /// To the next one that he seeks, wherever he writes.
  func seeks(older: Bool) { if let finds { says("holds", finds.id); says("key", older ? "enter" : "shift+enter") } }

  func says(_ words: Any...) { tells(words); if let what = words[0] as? String, what == "click" || what == "spans" { waits() } }
  private func tells(_ words: [Any]) {
    // With no furb behind it enter or a press begins one, whoever has the keys.
    if ended != nil { if words.first as? String == "click" || words as? [String] == ["key", "enter"] { again?() }; return }
    if var line = try? JSONSerialization.data(withJSONObject: words) { line.append(10); sends?(line) }
  }
  /// How often he pressed something. What he strikes next waits until furb has heard it, and the field that it opens has the keys: for a second at most.
  @ObservationIgnored private var pressed = 0
  @ObservationIgnored var holdsKeys = false
  @ObservationIgnored var letsKeys: (() -> Void)?
  @ObservationIgnored var again: (() -> Void)?
  func waits() {
    pressed += 1; holdsKeys = true; tells(["heard", pressed])
    Task { [n = pressed] in try? await Task.sleep(for: .seconds(1)); if n == pressed { lets() } }
  }
  func lets() { if holdsKeys { holdsKeys = false; letsKeys?() } }
  private func heard(_ n: Int) { if n == pressed, !over.contains(where: { $0.list || $0.writes }) { lets() } }
  func writes(_ text: String, _ at: Int) { wrote += 1; kept = (text, at); says("draft", text, at, wrote) }

  func hears(_ act: Act) {
    switch act {
    case .parts(let parts):
      late += parts
      // The page before it stays until the session of a newer furb stands, for a second at most.
      if anew, !head.id.isEmpty, !late.contains(where: { if case .head(let one) = $0 { !one.id.isEmpty } else { false } }) { Task { try? await Task.sleep(for: .seconds(1)); if anew { comes() } } } else { comes() }
    case .form(let form):
      if form != 2 { ended = "This app and your furb are not of one age. Open the app again, and bring furb up to date by: furb update" }
      anew = true; late = []
      if !talk.rows.isEmpty { says("older", "\(talk.rows.count)") }
    case .copy(let words): copies(words)
    case .opens(let id): opened?(id)
    case .notify(let words): calls?(words)
    case .ended(let why): if why.isEmpty { closes?() } else { ended = why }
    case .leaves(let words): copies(words); notices.append([Piece("What you wrote could not be kept, so it stands in your clipboard", "warn")])
    case .status: break
    }
  }
  private func hears(_ part: Part) {
    switch part {
    case .side(let all): projects = all
    case .session(let id, let one): if let one { if let box = sessions[id] { box.it = one } else { sessions[id] = Box(one) } } else { sessions[id] = nil }
    case .head(let one): if head != one { head = one }
    case .beside(let one): beside = one
    case .accounts(let all): accounts = all
    case .notices(let all): notices = all
    case .heard(let n): DispatchQueue.main.async { self.heard(n) }
    case .talk(var one):
      let was = talk
      if let old = older {
        if old.first == nil { older!.first = one.goes }
        if one.goes == older!.first { one.goes = old.goes } else { one.goes.n += old.goes.n }
        // The first rows of what is here so far can be parts of what stood there whole.
        let had = Set(old.rows)
        if let n = one.rows.firstIndex(where: had.contains), let at = old.rows.firstIndex(of: one.rows[n]) { if at > n { one.rows.replaceSubrange(..<n, with: old.rows[..<at]); one.more = true } else { older!.rows = [] } }
      }
      talk = one; talk.parts(after: was)
    case .row(let key, let node): if let box = rows[key] { box.it = node } else { rows[key] = Box(node) }
    case .gone(let key): rows[key] = nil
    case .section(let key, let one): if let box = sections[key], one != nil { box.it = one } else { sections[key] = one.map { Box($0) } }
    case .image(let sha, let bytes): images[sha] = bytes.flatMap(Image.of)
    case .card(let one): card = one
    case .answered(let one): answered = one
    case .over(let id, let one):
      if let at = over.firstIndex(where: { $0.id == id }) { if let one { over[at] = one } else { over.remove(at: at) } } else if let one { over.append(one) }
    case .list(let id, let all): lists[id] = all
    case .draft(let one): draft = one; if one.n == wrote { kept = (one.text, one.at) }
    }
  }
  private func comes() {
    let parts = late, again = anew
    late = []; anew = false
    if again {
      let stay = Set(parts.compactMap { switch $0 { case .row(let key, _): key; case .session(let id, _): id; default: nil } })
      let stood = talk.rows
      if !stood.isEmpty { older = (stood, talk.goes, nil) }
      rows = rows.filter { stay.contains($0.key) || stood.contains($0.key) }; sessions = sessions.filter { stay.contains($0.key) }; over = []; sections = [:]; lists = [:]; card = nil; answered = []
    }
    for one in parts { hears(one) }
    if again, wrote > 0, let kept { says("draft", kept.0, kept.1, wrote) }
  }
}
