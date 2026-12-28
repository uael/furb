import Foundation

/// What a line says. What is not there is empty, so a side passes over what it does not know.
@dynamicMemberLookup nonisolated struct Said: @unchecked Sendable {
  let it: Any?
  init(_ it: Any?) { self.it = it }
  subscript<One: Told>(dynamicMember name: String) -> One { One(self[name]) }
  subscript(_ name: String) -> Said { Said((it as? [String: Any])?[name]) }
  subscript(_ n: Int) -> Said { (it as? [Any]).flatMap { n < $0.count ? Said($0[n]) : nil } ?? Said(nil) }
  var all: [Said] { (it as? [Any] ?? []).map(Said.init) }
  var words: String { it as? String ?? "" }
  var number: Double { (it as? NSNumber)?.doubleValue ?? 0 }
  var count: Int { Int(number) }
  var yes: Bool { (it as? NSNumber)?.boolValue ?? false }
  var stands: Bool { it != nil && !(it is NSNull) }
}

/// What can be read from a line: `said.name` gives it as what it is taken for.
nonisolated protocol Told { init(_ said: Said) }
nonisolated extension String: Told { init(_ said: Said) { self = said.words } }
nonisolated extension Double: Told { init(_ said: Said) { self = said.number } }
nonisolated extension Int: Told { init(_ said: Said) { self = said.count } }
nonisolated extension Bool: Told { init(_ said: Said) { self = said.yes } }
nonisolated extension Array: Told where Element: Told { init(_ said: Said) { self = said.all.map(Element.init) } }
nonisolated extension Node?: Told { init(_ said: Said) { self = Node.of(said) } }

/// Some words with their look, and what a press on them does.
nonisolated struct Piece: Hashable, Sendable, Told {
  var text: String, look = "", on = ""
  init(_ said: Said) { text = said[0].words; look = said[1].words; on = said[2].words }
  init(_ text: String, _ look: String = "", on: String = "") { self.text = text; self.look = look; self.on = on }
  var looks: Set<Substring> { Set(look.split(separator: " ")) }
  var icon: String? { look.split(separator: " ").first { $0.hasPrefix("icon-") }.map { String($0.dropFirst(5)) } }
  var blank: Bool { text.allSatisfy(\.isWhitespace) && icon == nil }
}
nonisolated extension String {
  var capital: String { prefix(1).uppercased() + dropFirst() }
}
nonisolated extension [Piece] {
  init(_ said: Said) { self = said.all.map(Piece.init).filter { !$0.text.isEmpty } }
  var blank: Bool { allSatisfy(\.blank) }
  var signs: [Piece] { filter { $0.icon != nil } }
  var words: [Piece] { filter { $0.icon == nil } }
  var text: String { map(\.text).joined() }
  /// With one gap between what stands in columns, which only rows of letters need.
  var close: [Piece] {
    var all: [Piece] = [], open = false
    for one in trimmed {
      var next = one
      if open { next.text = String(one.text.drop(while: \.isWhitespace)); if next.text.isEmpty { continue } }
      open = next.text.hasSuffix("  "); next.text.replace(/\s{2,}/, with: "   "); all.append(next)
    }
    return all
  }
  /// Without the room at both ends, which only rows of letters need.
  var trimmed: [Piece] {
    var all = self
    while let one = all.first, one.blank { all.removeFirst() }
    while let one = all.last, one.blank { all.removeLast() }
    if let one = all.first { all[0].text = String(one.text.drop(while: \.isWhitespace)) }
    if let one = all.last { all[all.count - 1].text = String(one.text.reversed().drop(while: \.isWhitespace).reversed()) }
    return all
  }
  /// What stands before the room that a list fills between its two sides, and what stands behind it.
  var sides: ([Piece], [Piece]) {
    guard let at = firstIndex(where: { $0.looks.contains("fills") }) else { return (trimmed, []) }
    // A name can bring the room behind it itself.
    let left = self[at].blank ? self[..<at] : self[...at]
    return (Array(left).trimmed, self[left.endIndex...].filter { !$0.blank || !$0.looks.contains("fills") }.trimmed)
  }
  /// Beside each other what one press does.
  var groups: [[Piece]] {
    reduce(into: [[Piece]]()) { all, one in if one.blank { if !all.isEmpty { all[all.count - 1].append(Piece(" ")) }; return }; if let last = all.last?.last, last.on == one.on { all[all.count - 1].append(one) } else { all.append([one]) } }.map(\.trimmed)
  }
}

nonisolated struct How: Hashable, Sendable {
  var lead: [Piece] = [], right: [Piece] = [], rest: [Piece] = [], title: [Piece] = [], foot: [Piece] = []
  var on = "", fill = "", ink = "", edge = "", code = false, cut = false, left = 0
  init(_ said: Said) {
    lead = said.lead; right = said.right; rest = said.rest; title = said.title; foot = said.foot
    on = said.on; fill = said.fill; ink = said.ink; edge = said.edge; code = said["role"].words == "code" || said["mono"].yes; cut = said.cut; left = said.left
  }
}
nonisolated struct Line: Hashable, Sendable { var how: How, pieces: [Piece] }

/// What a widget draws, as an app needs it: with no row that is only air, and side by side as one what a person reads and marks as one.
nonisolated indirect enum Node: Hashable, Sendable {
  case words([Line]), code([Line]), fence([Line]), line(Line), parting(Line), column([Node]), row([Node]), plate(How, Node), cells([[[Piece]]]), field(String, String), picture(String, String, String, CGSize)

  init?(_ said: Said) {
    let how = How(said[1])
    switch said[0].words {
    case "t":
      var line = Line(how: how, pieces: .init(said[2]))
      if how.code {
        // Of what stands before a line of code only its number is none of it.
        line.pieces = how.lead.filter { !$0.looks.contains("aside") } + line.pieces; line.how.lead = how.lead.filter { $0.looks.contains("aside") && !$0.text.contains("└") }
        self = .code([line])
      } else if !how.rest.isEmpty && !line.pieces.contains(where: { $0.looks.contains("large") }) { self = .parting(line) }
      else if line.pieces.blank && how.lead.blank && how.right.blank { return nil }
      else if !how.on.isEmpty || !how.right.blank { self = .line(line) }
      else { self = .words([line]) }
    case "c", "f":
      guard let all = Node.column(said[2].all.compactMap { said[0].words == "f" ? Node($0[1]) : Node($0) }) else { return nil }
      self = all
    case "r":
      // A sign that leads to what stands beside it is only one of a terminal.
      let all = said[2].all.filter { one in one[0].words != "t" || !one[2].stands || [Piece](one[2]).contains { !$0.looks.contains("aside") || $0.icon != nil } }.compactMap { Node($0) }
      if all.isEmpty { return nil }
      self = all.count == 1 ? all[0] : .row(all)
    case "b":
      guard var inner = Node(said[2]) else { return nil }
      if case .code(let lines) = inner, how.ink.isEmpty, how.on.isEmpty { self = .fence(lines); return }
      if how.edge == "none" || how.edge.isEmpty, how.fill.isEmpty, how.title.blank, how.foot.blank { self = inner; return }
      var how = how
      if how.ink == "you" { how.right = inner.hour() }
      self = .plate(how, inner)
    case "table": self = .cells(said[2].all.map { $0.all.map { [Piece]($0) } })
    case "e": self = .field(said[1]["hint"].words, said[2].words)
    case "i": self = .picture(said[3].words, said[2].words, how.on, CGSize(width: said[1]["size"][0].number, height: said[1]["size"][1].number))
    default: return nil
    }
  }
  static func column(_ nodes: [Node]) -> Node? { let all = merged(nodes); return all.isEmpty ? nil : all.count == 1 ? all[0] : .column(all) }
  /// As one what stands below each other and is read and marked as one. Code comes in pieces that draw at once.
  static func merged(_ nodes: [Node]) -> [Node] {
    nodes.flatMap { if case .column(let inner) = $0 { inner } else { [$0] } }.reduce(into: [Node]()) { all, one in
      switch (all.last, one) {
      case (.words(let some)?, .words(let more)): all[all.count - 1] = .words(some + more)
      case (.code(let some)?, .code(let more)) where some.count < 300: all[all.count - 1] = .code(some + more)
      default: all.append(one)
      }
    }
  }
  mutating func hour() -> [Piece] {
    switch self {
    case .line(var line):
      let hour = line.how.right; line.how.right = []
      self = line.how.on.isEmpty ? .words([line]) : .line(line)
      return hour
    case .code(var lines): let hour = lines[0].how.right; lines[0].how.right = []; self = .code(lines); return hour
    case .column(var all):
      let hour = all[0].hour()
      self = Node.column(all) ?? self
      return hour
    default: return []
    }
  }
}
nonisolated extension Node {
  /// Without its own plate, where what holds it is one already.
  var bare: Node { if case .plate(let how, let inner) = self, how.ink != "you", how.on.isEmpty { inner } else { self } }
  /// How often the words stand in it. The widgets count so too.
  func count(_ sought: String) -> Int {
    func has(_ text: String) -> Int { text.lowercased().components(separatedBy: sought.lowercased()).count - 1 }
    return switch self {
    case .words(let lines), .code(let lines), .fence(let lines): lines.reduce(0) { $0 + has($1.pieces.text) }
    case .line(let line), .parting(let line): has(line.pieces.text)
    case .column(let nodes), .row(let nodes): nodes.reduce(0) { $0 + $1.count(sought) }
    case .plate(_, let node): node.count(sought)
    case .cells(let rows): rows.joined().reduce(0) { $0 + has($1.text) }
    case .field, .picture: 0
    }
  }
  static func of(_ said: Said) -> Node? { said[0].it is String ? Node(said) : Node.column(said.all.compactMap { Node($0) }) } }
