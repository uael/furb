import SwiftUI

struct Tree: View {
  let node: Node
  @Environment(\.letters) private var letters
  @Environment(\.plated) private var plated
  var body: some View {
    switch node {
    case .words(let lines): Words(words: letters.page(lines)).alignmentGuide(.firstTextBaseline) { _ in letters.words }.frame(maxWidth: letters.line / 88 * CGFloat(lines[0].how.w), alignment: .leading)
    case .code(let lines): Code(lines: lines)
    case .fence(let lines): Code(lines: lines, fence: true)
    case .line(let line): Row(line: line)
    case .parting(let line): Parting(line: line)
    case .column(let nodes): VStack(alignment: .leading, spacing: letters.words * (plated ? 0.6 : 0.9)) { all(nodes) }.wide()
    case .row(let nodes): HStack(alignment: .firstTextBaseline, spacing: 10) { all(nodes) }
    case .plate(let how, let node): Plate(how: how, node: node)
    case .cells(let rows): Cells(rows: rows)
    case .field(let hint, let said): Fills(hint: hint, said: said)
    case .bar(let shares):
      GeometryReader { room in HStack(spacing: 1) { each(shares) { Rectangle().fill(Color(look: $1.look)).frame(width: max(1, room.size.width * $1.size)) }; Rectangle().fill(Color.primary.opacity(0.08)) } }.frame(height: 6).clipShape(.capsule)
    case .picture(let sha, let name, let on, let size): Shot(sha: sha, name: name, on: on, size: size)
    }
  }
  private func all(_ nodes: [Node]) -> some View { each(nodes) { Tree(node: $1).padding(.top, $0 > 0 && $1.heads ? letters.words * 0.6 : 0) } }
}

struct Row: View {
  let line: Line
  @Environment(\.letters) private var letters
  var body: some View {
    let beside = letters.words < 28 ? AnyLayout(HStackLayout(alignment: .firstTextBaseline, spacing: 8)) : AnyLayout(VStackLayout(alignment: .leading))
    HStack(alignment: .firstTextBaseline, spacing: 8) {
      let those = line.how.right.filter { $0.icon == "open" } + line.how.lead.signs
      each(those) { _, sign in
        let folds = ["folded", "open"].contains(sign.icon)
        Sign(piece: sign).sized(size * (folds ? 0.75 : 1)).fontWeight(folds ? .semibold : nil).frame(width: letters.step - 8)
      }
      beside {
        Text(letters.text(line.pieces.trimmed, size: size)).lineLimit(line.how.cut ? phone ? 2 : 1 : nil).lineSpacing(3).modifier(Glows(on: line.glows)).wide()
        Facts(pieces: line.how.right.filter { $0.icon != "open" }, size: size)
      }.padding(.leading, those.isEmpty && line.how.lead.step > 1 ? letters.step : 0)  // so words stand still as a sign comes
    }.modifier(Lights(on: line.how.fill == "mark", able: !line.how.on.isEmpty, round: 6, sides: 6, ends: phone ? 6 : 3)).modifier(Pressed(name: line.how.on))
  }
  private var size: CGFloat { letters.words - 1 }
}
/// One light goes over each line that says what works now, all by one clock.
private struct Glows: ViewModifier {
  let on: Bool
  @Environment(\.accessibilityReduceMotion) private var still
  func body(content: Content) -> some View {
    if on, !still {
      content.mask {
        TimelineView(.animation(minimumInterval: 0.05)) { now in
          let at = now.date.timeIntervalSinceReferenceDate.truncatingRemainder(dividingBy: 1.8) - 0.4
          LinearGradient(colors: [.black.opacity(0.45), .black, .black.opacity(0.45)], startPoint: UnitPoint(x: at - 0.4, y: 0), endPoint: UnitPoint(x: at + 0.4, y: 0))
        }
      }
    } else { content }
  }
}
/// A press on all of it. What stands in it and does something goes first.
struct Pressed: ViewModifier {
  let name: String
  @Environment(Page.self) private var page
  @Environment(\.inside) private var inside
  func body(content: Content) -> some View {
    if name.isEmpty { content } else {
      let press = { page.presses(name, in: inside?.id) }
      content.onTapGesture(perform: press).accessibilityElement(children: .combine).accessibilityAddTraits(.isButton).accessibilityAction(.default, press)
        #if os(macOS)
        .overlay { RightPress { page.holds(inside?.id); page.says("menu", name, 0, 0) } }
        #endif
    }
  }
}
struct Facts: View {
  let pieces: [Piece], size: CGFloat
  var ink = Ink.words
  @Environment(\.letters) private var letters
  @Environment(Page.self) private var page
  var body: some View {
    each(pieces.groups) { _, group in
      let on = group[0].on, words = group.words.map { Piece($0.text, $0.look) }
      let all = HStack(spacing: 4) { each(group.signs) { Sign(piece: $1).accessibilityHidden($1.icon == words.text) }; if !words.isEmpty { Text(letters.text(words, size: size - 1, ink: ink)).monospacedDigit() } }.lineLimit(1).sized(size)
      if on == "key esc" { Button("Close", systemImage: "xmark") { page.presses(on) }.labelStyle(.iconOnly).small(14, 14).foregroundStyle(.secondary) }
      else if on.isEmpty || on.hasPrefix("tell ") { all.help(Double(on.trimmingPrefix("tell when ")).map { Date(timeIntervalSince1970: $0).formatted(date: .complete, time: .shortened) } ?? "") }
      else { Button { page.presses(on) } label: { all.contentShape(.rect) }.small(4, 12) }
    }
  }
}
struct Parting: View {
  let line: Line
  @Environment(\.letters) private var letters
  private var rule: some View { Rectangle().fill(Color.line).frame(minWidth: 16, minHeight: 1, maxHeight: 1) }
  var body: some View {
    HStack(spacing: 10) {
      rule
      if !line.pieces.blank { Text(letters.text(line.pieces.trimmed + line.how.right.map { Piece($0.text, "faint") }, size: letters.words - 2)).lineLimit(1).layoutPriority(1); rule }
    }.contentShape(.rect).modifier(Pressed(name: line.how.on))
  }
}
struct Plate: View {
  let how: How, node: Node
  @Environment(\.letters) private var letters
  var body: some View {
    if how.ink == "you" { his } else if how.edge == "quote" {
      Tree(node: node).padding(.leading, 14).padding(.vertical, 3).overlay(alignment: .leading) { Capsule().fill(Color.primary.opacity(0.3)).frame(width: 2) }
    } else {
      VStack(alignment: .leading, spacing: 8) {
        if !how.title.blank { Text(letters.text(how.title.trimmed, size: letters.words - 1, bold: true)) }
        Tree(node: node)
        if !how.foot.blank { Text(letters.text(how.foot.trimmed, size: letters.words - 1.5, ink: .dim)) }
      }.environment(\.plated, true).wide().pad(14, 12)
        .background(["warn", "bad"].contains(how.ink) ? Color(look: how.ink).opacity(0.1) : .wash, in: .rect(cornerRadius: 12))
        .modifier(Pressed(name: how.on))
    }
  }
  private var his: some View {
    let said = Hugs { Tree(node: node) }.environment(\.plated, true).pad(14, 9).background(Color.primary.opacity(0.08), in: .rect(cornerRadius: 18)), facts = HStack(spacing: 8) { Facts(pieces: how.right, size: min(letters.words, 20) - 1) }
    return Group {
      if phone { VStack(alignment: .trailing, spacing: 5) { said; if !how.right.blank { facts.padding(.trailing, 6) } }.padding(.leading, 44).frame(maxWidth: .infinity, alignment: .trailing) }
      else { HStack(alignment: .bottom, spacing: 8) { Spacer(minLength: 80); facts.padding(.bottom, 8); said } }
    }.padding(.vertical, 4)
  }
}
/// As wide as what it holds, where there is room. With `least` as high instead, and never lower than that. With `most` its parts share that height, which `fixedSize` does not see to.
struct Hugs: Layout {
  var least, most: CGFloat?
  func sizeThatFits(proposal: ProposedViewSize, subviews: Subviews, cache: inout ()) -> CGSize {
    let one = subviews[0]
    if let most { return one.sizeThatFits(.init(width: proposal.width, height: most)) }
    guard let least else { return one.sizeThatFits(.init(width: min(one.sizeThatFits(.unspecified).width, proposal.width ?? .infinity), height: nil)) }
    let all = one.sizeThatFits(.init(width: proposal.width, height: nil))
    return CGSize(width: proposal.width ?? all.width, height: min(all.height, max(least, proposal.height ?? (least > 0 ? 0 : .infinity))))
  }
  func placeSubviews(in room: CGRect, proposal: ProposedViewSize, subviews: Subviews, cache: inout ()) { subviews[0].place(at: room.origin, proposal: .init(room.size)) }
}

/// In a view each line wraps. In the talk its result stands at its right, and a long one moves sideways on a Mac.
struct Code: View {
  let lines: [Line]
  var fence = false
  @Environment(\.letters) private var letters
  @Environment(\.plated) private var plated
  @Environment(\.wraps) private var wraps
  @State private var over = false
  @State private var facts: CGFloat = 0
  @State private var open: Set<Int> = []
  @State private var wide: CGFloat = 0
  private var most: CGFloat { phone ? 190 : min(340, wide * 0.45) }
  private func came(_ n: Int) -> some View { HStack(spacing: 6) { Facts(pieces: lines[n].how.right, size: min(letters.words, 20) - 1) }.frame(maxWidth: most, alignment: .trailing).fixedSize().padding(.leading, lines[n].how.right.blank ? 0 : 8) }
  private var copy: Bool { phone && fence }  // a phone has no pointer, so the button always stands there
  /// A long line fades out at the edge, or in front of what came of it.
  private func free(_ gives: Bool) -> some View {
    let fades = HStack(spacing: 0) { Rectangle(); LinearGradient(colors: [.black, .clear], startPoint: .leading, endPoint: .trailing).frame(width: 18) }
    return VStack(spacing: 0) { each(gives ? lines : []) { n, _ in HStack(spacing: 0) { fades; came(n).hidden() }.frame(height: letters.high) }; fades }
  }
  /// What came of each line, over the end of that line alone.
  private var beside: some View {
    VStack(alignment: .trailing, spacing: 0) {
      each(lines) { n, line in
        came(n).frame(height: letters.high)
          .opacity(over && n == 0 ? 0 : 1).contentShape(.rect).modifier(Pressed(name: line.how.on))
      }
    }.onGeometryChange(for: CGFloat.self) { $0.size.width } action: { facts = $0 }
  }
  /// On a phone nothing moves sideways: a line of a program is one row, which a press or a search opens.
  private func rows(_ gutter: Gutter?) -> some View {
    VStack(alignment: .leading, spacing: 0) {
      each(lines) { n, line in
        HStack(alignment: .firstTextBaseline, spacing: 0) {
          if let gutter { Text(AttributedString(gutter.rows[n].sign)).frame(width: gutter.wide, alignment: .leading) }
          Text(letters.text(line.pieces, code: true)).lineLimit(open.contains(n) ? nil : 1).lineSpacing(3).textSelection(.enabled).wide()
          if !line.how.right.blank { came(n).frame(minHeight: line.how.right.contains { $0.on.hasPrefix("stop ") } ? 36 : 0).contentShape(.rect).modifier(Pressed(name: line.how.on)) }  // room for a finger
        }.frame(minHeight: letters.high).background(Color(Gutter.ground(line.how.fill) ?? .clear)).contentShape(.rect).onTapGesture { open.formSymmetricDifference([n]) }
      }
    }
  }
  var body: some View {
    let bare = wraps && !fence, whole = wraps || copy || phone && lines.contains { $0.pieces.contains { $0.looks.contains("hit") } }, gives = !fence && lines.contains { !$0.how.right.blank }, words = letters.lines(lines.map(\.pieces)), gutter = Gutter(lines, letters, wraps: whole, pad: bare ? 6 : 0)
    if bare { Words(words: words, gutter: gutter) } else {
      Group {
        if whole { Words(words: words, gutter: gutter) } else if phone { rows(gutter) } else {
          ScrollView(.horizontal) { Words(words: words, hugs: true, gutter: gutter) }.scrollIndicators(.never).scrollBounceBehavior(.basedOnSize, axes: .horizontal).contentMargins(.trailing, min(facts, most) + 18, for: .scrollContent).wide().onGeometryChange(for: CGFloat.self) { $0.size.width } action: { wide = $0 }
            .mask { free(gives) }.overlay(alignment: .topTrailing) { if gives { beside } }
        }
      }.padding(.trailing, copy && gutter == nil ? 24 : 0).padding(.horizontal, plated ? 0 : 14)
        .background(alignment: .top) { if !whole, !phone, let gutter { VStack(spacing: 0) { each(gutter.rows) { Color(Gutter.ground($1.fill) ?? .clear).frame(height: letters.high) } } } }
        .padding(.vertical, plated ? 0 : 10).background(plated ? .clear : fence ? Color.primary.opacity(0.025) : .wash, in: .rect(cornerRadius: 10)).overlay { if fence, !plated { RoundedRectangle(cornerRadius: 10).strokeBorder(Color.line) } }
        .overlay(alignment: .topTrailing) { Group { if over || copy { Button("Copy", systemImage: "square.on.square") { copies(lines.map(\.pieces.text).joined(separator: "\n")) }.labelStyle(.iconOnly).small(11, 12).help("Copy") } else if fence, CGFloat(lines[0].pieces.text.count + 10) * letters.code * 0.62 < wide { Text(lines[0].how.right.trimmed.text).sized(letters.words - 3) } }.foregroundStyle(.secondary).padding(plated ? 0 : 11) }
        .onHover { over = $0 }
    }
  }
}
struct Gutter: Equatable {
  struct Row: Equatable { let sign: NSAttributedString, fill, on: String }
  let rows: [Row], wide, pad, trail: CGFloat, wraps: Bool
  init?(_ lines: [Line], _ letters: Letters, wraps: Bool, pad: CGFloat) {
    guard lines.contains(where: { !$0.how.lead.blank || Gutter.ground($0.how.fill) != nil }) else { return nil }
    let leads = lines.map(\.how.lead), bare = pad > 0 ? 0 : leads.filter { !$0.blank }.map(\.step).min() ?? 0
    rows = zip(lines, leads).map { line, lead in
      let sign = NSMutableAttributedString(attributedString: letters.lines([lead]))
      sign.deleteCharacters(in: NSRange(0..<min(bare, sign.length)))
      return Row(sign: sign, fill: line.how.fill, on: line.how.on)
    }
    wide = ceil(rows.map { $0.sign.size().width }.max() ?? 0) + pad; self.pad = pad; trail = phone && pad == 0 ? 24 : pad; self.wraps = wraps
  }
  static func ground(_ fill: String) -> Ink? { ["plus": Ink.good.withAlphaComponent(0.14), "minus": .bad.withAlphaComponent(0.14), "mark": .accent.withAlphaComponent(0.16), "live": .accent.withAlphaComponent(0.08)][fill] }
}
extension EnvironmentValues { @Entry var wraps = false; @Entry var inside: Over? }

struct Sections: View {
  let over: Over
  @Environment(Page.self) private var page
  var body: some View {
    ScrollViewReader { to in
      ScrollView {
        LazyVStack(alignment: .leading, spacing: 0, pinnedViews: .sectionHeaders) {
          ForEach(over.sections, id: \.self) { key in
            Color.clear.frame(height: 0).id(key)
            if let box = page.sections["\(over.id) \(key)"], case let one = box.it {
              Section {
                each(one.rows) { n, node in
                  Group { if case .code = node { Tree(node: node) } else { Tree(node: node).pad(14, 5) } }.id("\(key)\n\(n)")
                }
                if !one.rows.isEmpty { Color.clear.frame(height: 14) }
              } header: { if let head = one.head { Tree(node: head).pad(14, 8).background(.bar) } }
            }
          }
        }
      }.task(id: over.goes) { await goes(to) }
    }.environment(\.wraps, true).environment(\.inside, over)
  }
  /// To the section where furb brings him, then to its marked line: how tall all before it is shows only once drawn.
  private func goes(_ to: ScrollViewProxy) async {
    let key = over.goes.key; guard over.goes.n > 0 else { return }
    for n in 0..<12 {
      let lit = page.lit?(); if lit == true { return }
      let at = page.sections["\(over.id) \(key)"]?.it.rows.firstIndex { if case .code(let lines) = $0 { lines.contains { $0.how.fill == "mark" } } else { false } }
      if lit == nil, at != nil || n < 4 { to.scrollTo(at.map { "\(key)\n\($0)" } ?? key, anchor: .top) }
      guard (try? await Task.sleep(for: .milliseconds(60))) != nil else { return }
    }
  }
}
struct Fills: View {
  let hint, said: String
  @Environment(Page.self) private var page
  @Environment(\.inside) private var inside
  @State private var text = ""
  @FocusState private var writes: Bool
  var body: some View {
    VStack(alignment: .leading, spacing: 10) {
      TextField(hint, text: $text, axis: .vertical).autocorrectionDisabled().textFieldStyle(.plain).lineLimit(1...12).focused($writes)
        .onKeyPress(keys: [.return]) { press in
          #if os(macOS)
          if press.modifiers.contains(.shift), let field = NSApp.keyWindow?.firstResponder as? NSTextView { field.insertNewlineIgnoringFieldEditor(nil); return .handled }
          #endif
          does("enter"); return .handled
        }.onKeyPress(.escape) { does("esc"); return .handled }
      if let one = inside?.keys.first(where: { $0.key == "enter" }) {
        HStack {
          Spacer()
          Button("Cancel") { does("esc") }.buttonStyle(.bordered).tint(.primary)
          Button(one.does.capital) { does("enter") }.main()
        }.controlSize(.small)
      }
    }.onAppear { text = said; writes = true }.onChange(of: writes) { if $1 { page.lets() } }.onChange(of: text) { if $1 != said { page.holds(inside?.id); page.says("fills", $1) } }
  }
  /// Return can come before a change of the text is told.
  private func does(_ key: String) { page.holds(inside?.id); if key == "enter" { page.says("fills", text) }; page.key(key) }
}
struct Turns: View {
  let item: Item
  @Environment(Page.self) private var page
  var body: some View {
    Group {
      if let yes = item.on { Toggle(item.left.text, isOn: Binding(get: { yes }, set: { _ in page.presses("sheet \(item.name)") })).toggleStyle(.switch).controlSize(.mini) }
      if !item.picks.isEmpty { Picker(item.left.text, selection: Binding(get: { item.picked }, set: { to in page.presses(item.picks.first { $0.text == to }?.on ?? "") })) { ForEach(item.picks, id: \.text) { Text($0.text.capital) } } }
    }.labelsHidden().fixedSize()
    each(item.ways) { _, way in Button(way.text) { page.presses(way.on) } }
  }
}
struct Shot: View {
  let sha, name, on: String, size: CGSize
  @Environment(Page.self) private var page
  var body: some View {
    if let image = page.images[sha] {
      image.resizable().aspectRatio(contentMode: .fit).clipShape(.rect(cornerRadius: 10))
        .overlay { RoundedRectangle(cornerRadius: 10).strokeBorder(Color.line) }.modifier(Pressed(name: on)).accessibilityLabel(name)
        .help(name).frame(maxWidth: min(size.width / 2, 620), maxHeight: min(size.height / 2, 420), alignment: .leading)
    } else { Text(name).foregroundStyle(.secondary) }
  }
}
struct Cells: View {
  let rows: [[[Piece]]]
  @Environment(\.letters) private var letters
  private func most(_ at: Int) -> Int { rows.map { at < $0.count ? $0[at].text.count : 0 }.max()! }
  var body: some View {
    let needs = rows[0].indices.reduce(0) { $0 + 20 + letters.words / 2 * CGFloat(min(20, most($1))) }
    ViewThatFits(in: .horizontal) { grid.frame(idealWidth: needs, maxWidth: .infinity, alignment: .leading); cards.wide() }
  }
  private func reads(_ n: Int, _ at: Int, card: Bool = false) -> AttributedString {
    letters.text(rows[n][at].trimmed, bold: n == 0 || card && at == 0, ink: card && at > 0 ? .dim : .words)
  }
  private var grid: some View {
    let long = rows[0].indices.contains { most($0) > 13 }  // columns that share the room are all as wide as the widest
    return Grid(alignment: .topLeading, horizontalSpacing: 20, verticalSpacing: 0) {
      each(rows) { n, row in
        if n > 0 { Divider().gridCellUnsizedAxes(.horizontal) }
        GridRow {
          each(row) { at, _ in
            Text(reads(n, at)).lineSpacing(3).textSelection(.enabled).fixedSize(horizontal: most(at) < 14, vertical: true)
              .frame(maxWidth: (long ? most(at) > 13 : at == row.count - 1) ? .infinity : nil, alignment: .leading).padding(.vertical, 8)
          }
        }
      }
    }
  }
  private var cards: some View {
    VStack(alignment: .leading, spacing: 0) {
      each(rows) { n, row in
        if n > 1 { Divider() }
        if n > 0 { Text(row.indices.dropFirst().reduce(reads(n, 0, card: true)) {
          let name = rows[0].count > 2 && $1 < rows[0].count ? (rows[0][$1].text + "  ").replacing(" ", with: "\u{a0}") : ""
          return $0 + letters.text([Piece(($1 > 1 && max(most($1), most($1 - 1)) < 14 ? "   " : "\n") + name, "faint")]) + reads(n, $1, card: true)
        }).lineSpacing(5).monospacedDigit().padding(.vertical, 11) }
      }
    }.padding(.horizontal, 14).background(Color.wash, in: .rect(cornerRadius: 12))
  }
}

func each<One, Drawn: View>(_ all: [One], @ViewBuilder _ draws: @escaping (Int, One) -> Drawn) -> some View { ForEach(Array(all.enumerated()), id: \.offset) { draws($0, $1) } }
extension View {
  func mid(_ most: CGFloat) -> some View { frame(maxWidth: most).padding(.horizontal, phone ? 18 : 28).frame(maxWidth: .infinity) }
  func main() -> some View { buttonStyle(.borderedProminent).tint(.filled) }
  func sized(_ letters: CGFloat) -> some View { font(.system(size: letters)) }
  func wide() -> some View { frame(maxWidth: .infinity, alignment: .leading) }
  func pad(_ sides: CGFloat, _ ends: CGFloat) -> some View { padding(.horizontal, sides).padding(.vertical, ends) }
  /// A finger needs 44 points, so on a phone a sign or a word hears a press around it too.
  func small(_ sides: CGFloat = 5, _ ends: CGFloat = 4) -> some View { buttonStyle(Reaches(sides: phone ? sides : 5, ends: phone ? ends : 4)) }
}
struct Lights: ViewModifier {
  var on = false, able = true, round: CGFloat = 8, sides: CGFloat = 0, ends: CGFloat = 0
  @State private var over = false
  func body(content: Content) -> some View { content.pad(sides, ends).contentShape(.rect).background(on ? Color.accent.opacity(0.18) : over && able ? .wash : .clear, in: .rect(cornerRadius: round)).onHover { over = $0 }.pad(-sides, -ends) }
}
struct Reaches: ButtonStyle {
  let sides, ends: CGFloat
  func makeBody(configuration one: Configuration) -> some View { one.label.modifier(Lights(round: 6, sides: sides, ends: ends)).opacity(one.isPressed ? 0.5 : 1) }
}
extension Seen { func inside<One: Seen>(_ kind: One.Type) -> [One] { (self as? One).map { [$0] } ?? subviews.flatMap { $0.inside(kind) } } }
extension NSLayoutManager { func row(_ sign: Int) -> CGRect { lineFragmentRect(forGlyphAt: glyphIndexForCharacter(at: sign), effectiveRange: nil) } }
/// The ground of code between words has round ends, and ends with the words of each row.
nonisolated class Lays: NSLayoutManager {
  var from = CGPoint.zero
  override func fillBackgroundRectArray(_ all: UnsafePointer<CGRect>, count: Int, forCharacterRange range: NSRange, color: Ink) {
    let chip = color == .chip, those = glyphRange(forCharacterRange: range, actualCharacterRange: nil)
    guard chip || phone else { return super.fillBackgroundRectArray(all, count: count, forCharacterRange: range, color: color) }
    let face = textStorage!.attribute(.font, at: range.location, effectiveRange: nil) as! Face
    enumerateLineFragments(forGlyphRange: those) { [self] line, _, room, row, _ in
      let part = NSIntersectionRange(those, row); var one = boundingRect(forGlyphRange: part, in: room).offsetBy(dx: from.x, dy: from.y)
      if chip { one = CGRect(x: max(one.minX - 3, 0), y: line.minY + location(forGlyphAt: part.location).y - face.ascender - 1.5, width: one.width + min(one.minX, 3), height: face.ascender - face.descender + 3) }
      Outline(cgPath: Path(roundedRect: one, cornerRadius: chip ? 4 : 0).cgPath).fill()
    }
  }
}
extension Paper {
  /// What is new of it. `lit` and `shows` of the page then ask here.
  func takes(_ words: NSAttributedString, _ new: Gutter?) {
    if gutter != new { gutter = new; if new?.rows.contains(where: { $0.fill == "mark" }) == true { page?.lit = { [weak self] in self?.lit() } } }
    if signs.isEqual(to: words) { return }
    sets(words); begins = [0]
    if new != nil { for (n, sign) in words.string.utf16.enumerated() where sign == 10 { begins.append(n + 1) } }
    words.enumerateAttribute(.hit, in: words.whole) { yes, at, _ in if yes != nil { page?.shows = { [weak self] in self?.shows(at) ?? false } } }
  }
  private func place(_ n: Int) -> CGRect {
    func top(_ n: Int) -> CGFloat { (begins[n] < signs.length ? lays.row(begins[n]) : lays.extraLineFragmentRect).minY }
    return CGRect(x: 0, y: top(n), width: bounds.width, height: (n + 1 < begins.count ? top(n + 1) : lays.usedRect(for: room).maxY) - top(n))
  }
  func line(_ y: CGFloat) -> Int {
    guard signs.length > 0 else { return 0 }
    if y >= lays.extraLineFragmentRect.minY, lays.extraLineFragmentRect.height > 0 { return begins.count - 1 }
    let sign = lays.characterIndexForGlyph(at: lays.glyphIndex(for: CGPoint(x: 0, y: y), in: room))
    return max((begins.firstIndex { $0 > sign } ?? begins.count) - 1, 0)
  }
  func number(_ at: CGPoint) -> Int? {
    guard let gutter, at.x < gutter.wide, bounds.contains(at), case let n = line(at.y), gutter.rows.indices.contains(n), !gutter.rows[n].on.isEmpty else { return nil }
    return n
  }
  /// Draws what is not of the words, and gives where each of these lines stands.
  @discardableResult func paints(_ dirty: CGRect, _ picks: ClosedRange<Int>? = nil) -> [Int: CGRect] {
    guard let gutter, gutter.rows.count == begins.count, case let first = line(dirty.minY) else { return [:] }
    let those = Dictionary(uniqueKeysWithValues: (first...max(line(dirty.maxY), first)).map { ($0, place($0)) })
    for (n, at) in those {
      if gutter.wraps, let ink = picks?.contains(n) == true ? Ink.accent.withAlphaComponent(0.22) : Gutter.ground(gutter.rows[n].fill) { ink.setFill(); Outline(rect: at).fill() }
      gutter.rows[n].sign.draw(at: CGPoint(x: gutter.pad, y: at.minY))
    }
    return those
  }
  /// Whether the line that is marked stands on the screen, to which it goes.
  func lit() -> Bool? {
    guard window != nil, let n = gutter?.rows.firstIndex(where: { $0.fill == "mark" }), begins.indices.contains(n) else { return nil }
    return shows(NSRange(location: begins[n], length: 0))
  }
  func shows(_ at: NSRange) -> Bool {
    guard window != nil, NSMaxRange(at) <= signs.length else { return false }
    let place = lays.boundingRect(forGlyphRange: lays.glyphRange(forCharacterRange: at, actualCharacterRange: nil), in: room).offsetBy(dx: gutter?.wide ?? 0, dy: 0)
    var stands = true, around = enclosingScrollView
    // A view scrolls only the one right around it, which here moves a long line sideways.
    while let one = around {
      let all = one.inner, free = one.sight, here = convert(place, to: all)
      if !free.contains(here) {
        stands = false
        one.moves(here.minX < free.minX || here.maxX > free.maxX ? here.midX - free.midX : 0, here.minY < free.minY || here.maxY > free.maxY ? here.midY - free.midY : 0)
      }
      around = one.superview?.enclosingScrollView
    }
    return stands
  }
}
