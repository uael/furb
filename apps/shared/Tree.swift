import SwiftUI

/// Draws what a widget says, each form with the part of the system that a person knows for it.
struct Tree: View {
  let node: Node
  @Environment(\.letters) private var letters
  @Environment(\.plated) private var plated
  var body: some View {
    switch node {
    case .words(let lines): Words(words: letters.page(lines)).frame(maxWidth: letters.line, alignment: .leading)
    case .code(let lines): Code(lines: lines)
    case .fence(let lines): Code(lines: lines, fence: true)
    case .line(let line): Row(line: line)
    case .parting(let line): Parting(line: line)
    case .column(let nodes): VStack(alignment: .leading, spacing: letters.words * (plated ? 0.6 : 0.8)) { ForEach(Array(nodes.enumerated()), id: \.offset) { Tree(node: $1).environment(\.letters, letters.past(nodes[..<$0])) } }.frame(maxWidth: .infinity, alignment: .leading)
    case .row(let nodes): HStack(alignment: .firstTextBaseline, spacing: 10) { ForEach(Array(nodes.enumerated()), id: \.offset) { Tree(node: $1).environment(\.letters, letters.past(nodes[..<$0])) } }
    case .plate(let how, let node): Plate(how: how, node: node)
    case .cells(let rows): Cells(rows: rows)
    case .field(let hint, let said): Fills(hint: hint, said: said)
    case .picture(let sha, let name, let on, let size): Shot(sha: sha, name: name, on: on, size: size)
    }
  }
}

/// One row that a press opens or that says when it was, with its sign at the left and its facts at the right.
struct Row: View {
  let line: Line
  @Environment(\.letters) private var letters
  @Environment(Page.self) private var page
  @State private var over = false
  var body: some View {
    HStack(alignment: .firstTextBaseline, spacing: 8) {
      ForEach(line.how.lead.filter { $0.icon != nil }, id: \.self) { sign in
        if sign.icon == "folded" || sign.icon == "open" { Image(systemName: "chevron.right").font(.system(size: size * 0.75, weight: .semibold)).rotationEffect(.degrees(sign.icon == "open" ? 90 : 0)).foregroundStyle(over ? .secondary : .tertiary).frame(width: size + 2).accessibilityLabel(sign.icon == "open" ? "open" : "folded") }
        else { Sign(piece: sign).font(.system(size: size)).frame(width: size + 2) }
      }
      Text(letters.read(line.pieces.trimmed, size: size)).lineLimit(line.how.cut ? 1 : nil).truncationMode(.tail).lineSpacing(3).frame(maxWidth: .infinity, alignment: .leading)
      Facts(pieces: line.how.right.filter { $0.icon != "open" && $0.icon != "folded" }, size: size)
    }.background { if line.how.fill == "mark" { RoundedRectangle(cornerRadius: 6, style: .continuous).fill(Color.ember.opacity(0.16)).padding(.horizontal, -6).padding(.vertical, -3) } }
      .contentShape(.rect).onHover { over = $0 && !line.how.on.isEmpty }
      .modifier(Pressed(name: line.how.on))
  }
  private var size: CGFloat { letters.words - 1 }
}
/// A press on all of it. What stands in it and does something goes first.
struct Pressed: ViewModifier {
  let name: String
  @Environment(Page.self) private var page
  @Environment(\.inside) private var inside
  func body(content: Content) -> some View {
    if name.isEmpty { content } else {
      content.onTapGesture { page.presses(name, in: inside?.id) }.accessibilityElement(children: .combine).accessibilityAddTraits(.isButton).accessibilityAction { page.presses(name, in: inside?.id) }
        #if os(macOS)
        .overlay { RightPress { page.holds(inside?.id); page.says("menu", name, 0, 0) } }
        #endif
    }
  }
}
struct Facts: View {
  let pieces: [Piece], size: CGFloat
  @Environment(\.letters) private var letters
  @Environment(Page.self) private var page
  var body: some View {
    ForEach(Array(pieces.groups.enumerated()), id: \.offset) { _, group in
      let on = group[0].on, words = group.filter { $0.icon == nil }
      if on == "key esc" { Button("Close", systemImage: "xmark") { page.says("click", on) }.labelStyle(.iconOnly).buttonStyle(.borderless).foregroundStyle(.secondary) }
      else if on.isEmpty || on.hasPrefix("tell ") {
        HStack(spacing: 4) { ForEach(group.filter { $0.icon != nil }, id: \.self) { Sign(piece: $0) }; Text(letters.text(words, size: size - 1)).monospacedDigit() }.lineLimit(1).help(told(on))
      } else {
        Button { page.says("click", on) } label: { HStack(spacing: 4) { ForEach(group.filter { $0.icon != nil }, id: \.self) { Sign(piece: $0) }; if !words.isEmpty { Text(letters.text(words.map { Piece($0.text, $0.look) }, size: size - 1)) } }.contentShape(.rect) }.buttonStyle(.borderless).lineLimit(1)
      }
    }
  }
  private func told(_ on: String) -> String { on.hasPrefix("tell when ") ? Double(on.dropFirst(10)).map { Date(timeIntervalSince1970: $0).formatted(date: .complete, time: .shortened) } ?? "" : "" }
}
struct Parting: View {
  let line: Line
  @Environment(\.letters) private var letters
  var body: some View {
    HStack(spacing: 10) {
      Rectangle().fill(Color.line).frame(height: 1)
      if !line.pieces.blank { Text(letters.text(line.pieces.trimmed + line.how.right.map { Piece($0.text, "faint") }, size: letters.words - 2)).lineLimit(1).layoutPriority(1); Rectangle().fill(Color.line).frame(height: 1) }
    }.contentShape(.rect).modifier(Pressed(name: line.how.on))
  }
}
struct Plate: View {
  let how: How, node: Node
  @Environment(\.letters) private var letters
  var body: some View {
    if how.ink == "you" { his } else if how.edge == "quote" {
      Tree(node: node).foregroundStyle(.secondary).padding(.leading, 14).overlay(alignment: .leading) { Capsule().fill(Color.line).frame(width: 3) }
    } else {
      VStack(alignment: .leading, spacing: 8) {
        if !how.title.blank { Text(letters.text(how.title.trimmed, size: letters.words - 1, bold: true)) }
        Tree(node: node)
        if !how.foot.blank { Text(letters.text(how.foot.trimmed, size: letters.words - 1.5, ink: .dim)) }
      }.environment(\.plated, true).frame(maxWidth: .infinity, alignment: .leading).padding(.horizontal, 14).padding(.vertical, 12)
        .background(["warn", "bad"].contains(how.ink) ? Color(how.ink == "bad" ? Ink.bad : .warn).opacity(0.1) : .wash, in: .rect(cornerRadius: 12, style: .continuous))
        .modifier(Pressed(name: how.on))
    }
  }
  /// What a person said: a plate at the right, as in Messages, with its hour beside it.
  private var his: some View {
    HStack(alignment: .bottom, spacing: 8) {
      Spacer(minLength: phone ? 24 : 80)
      HStack(spacing: 8) { Facts(pieces: how.right, size: letters.words - 1) }.padding(.bottom, 8)
      Hugs { Tree(node: node) }.environment(\.plated, true).padding(.horizontal, 14).padding(.vertical, 9).background(Color.primary.opacity(0.08), in: .rect(cornerRadius: 18, style: .continuous))
    }.padding(.vertical, 4)
  }
}
/// As wide as its words need, and no wider than it may be.
struct Hugs: Layout {
  func sizeThatFits(proposal: ProposedViewSize, subviews: Subviews, cache: inout ()) -> CGSize {
    let one = subviews[0], wide = one.sizeThatFits(.unspecified).width
    return one.sizeThatFits(.init(width: min(wide, proposal.width ?? .infinity), height: nil))
  }
  func placeSubviews(in room: CGRect, proposal: ProposedViewSize, subviews: Subviews, cache: inout ()) { subviews[0].place(at: room.origin, proposal: .init(room.size)) }
}

/// Lines of code with their numbers. In a view each one wraps, and in the talk a long one moves sideways and what came of it stands at its right.
struct Code: View {
  let lines: [Line]
  var fence = false
  @Environment(\.letters) private var letters
  @Environment(\.plated) private var plated
  @Environment(\.wraps) private var wraps
  @State private var over = false
  @State private var facts: CGFloat = 0
  @State private var wide: CGFloat = 0
  /// What came of a line leaves it more than half. The name of a language would cover code.
  private var most: CGFloat { min(340, wide * 0.45) }
  /// Where the code shows: each line fades out before what came of it. A ground of its own there would show, since the system tints a dark window by the desktop.
  private var free: some View {
    VStack(spacing: 0) {
      ForEach(Array(lines.enumerated()), id: \.offset) { _, line in
        HStack(spacing: 0) {
          Rectangle()
          if !line.how.right.blank { LinearGradient(colors: [.black, .clear], startPoint: .leading, endPoint: .trailing).frame(width: 18); HStack(spacing: 6) { Facts(pieces: line.how.right, size: letters.words - 1) }.frame(maxWidth: most, alignment: .trailing).fixedSize(horizontal: true, vertical: false).hidden() }
        }.frame(height: letters.high)
      }
      Rectangle()
    }
  }
  /// What came of each line, over the end of that line alone, so that the others have the whole width.
  private var beside: some View {
    VStack(alignment: .trailing, spacing: 0) {
      ForEach(Array(lines.enumerated()), id: \.offset) { n, line in
        HStack(spacing: 6) { Facts(pieces: line.how.right, size: letters.words - 1) }.frame(maxWidth: most, alignment: .trailing).fixedSize(horizontal: true, vertical: false).padding(.leading, line.how.right.blank ? 0 : 8).frame(height: letters.high)
          .opacity(over && n == 0 ? 0 : 1).contentShape(.rect).modifier(Pressed(name: line.how.on))
      }
    }.onGeometryChange(for: CGFloat.self) { $0.size.width } action: { facts = $0 }
  }
  var body: some View {
    let bare = wraps && !fence, words = letters.lines(lines.map(\.pieces)), gutter = Gutter(lines, letters, wraps: wraps, pad: bare ? 6 : 0)
    if bare { Words(words: words, gutter: gutter) } else {
      Group {
        if wraps { Words(words: words, gutter: gutter) } else {
          ScrollView(.horizontal) { Words(words: words, hugs: true, gutter: gutter) }.scrollIndicators(.automatic).scrollBounceBehavior(.basedOnSize, axes: .horizontal).contentMargins(.trailing, min(facts, most), for: .scrollContent).frame(maxWidth: .infinity, alignment: .leading).onGeometryChange(for: CGFloat.self) { $0.size.width } action: { wide = $0 }
            .modifier(Gives(way: !fence && lines.contains { !$0.how.right.blank }, free: free)).overlay(alignment: .topTrailing) { if !fence, lines.contains(where: { !$0.how.right.blank }) { beside } }
        }
      }.padding(.horizontal, plated ? 0 : 14)
        .background(alignment: .top) { if !wraps, lines.contains(where: { Gutter.ground($0.how.fill) != nil }) { VStack(spacing: 0) { ForEach(Array(lines.enumerated()), id: \.offset) { Color(Gutter.ground($1.how.fill) ?? .clear).frame(height: letters.high) } } } }
        .padding(.vertical, plated ? 0 : 10).background(plated ? .clear : Color.wash, in: .rect(cornerRadius: 10, style: .continuous))
        .overlay(alignment: .topTrailing) { if over || phone { Button("Copy", systemImage: "square.on.square") { copies(lines.map(\.pieces.text).joined(separator: "\n")) }.labelStyle(.iconOnly).buttonStyle(.borderless).padding(plated ? 0 : 9).help("Copy") } }
        .onHover { over = $0 }
    }
  }
}
private struct Gives<Free: View>: ViewModifier {
  let way: Bool, free: Free
  func body(content: Content) -> some View { if way { content.mask { free } } else { content } }
}
/// What stands before lines of code, the ground behind each, and what a press on its number does.
struct Gutter: Equatable {
  struct Row: Equatable { let sign: NSAttributedString, fill, on: String }
  let rows: [Row], wide, trail: CGFloat, wraps: Bool
  init?(_ lines: [Line], _ letters: Letters, wraps: Bool, pad: CGFloat) {
    guard lines.contains(where: { !$0.how.lead.blank || Gutter.ground($0.how.fill) != nil }) else { return nil }
    let leads = lines.map(\.how.lead), bare = wraps ? 0 : leads.filter { !$0.blank }.map { $0.text.prefix { $0 == " " }.count }.min() ?? 0
    rows = zip(lines, leads).map { line, lead in
      let sign = NSMutableAttributedString(attributedString: letters.lines([lead]))
      if !lead.blank { sign.deleteCharacters(in: NSRange(location: 0, length: bare)) }
      return Row(sign: sign, fill: line.how.fill, on: line.how.on)
    }
    wide = ceil(rows.map { $0.sign.size().width }.max() ?? 0) + pad; trail = pad; self.wraps = wraps
  }
  static func ground(_ fill: String) -> Ink? { ["plus": Ink.good.withAlphaComponent(0.14), "minus": .bad.withAlphaComponent(0.14), "mark": .ember.withAlphaComponent(0.16), "live": .ember.withAlphaComponent(0.08)][fill] }
}
extension EnvironmentValues { @Entry var wraps = false; @Entry var inside: Over? }

/// The rows of a view, of which only those near the screen are drawn. The head of a section stays while its rows pass below it.
struct Sections: View {
  let over: Over
  @Environment(Page.self) private var page
  var body: some View {
    ScrollViewReader { to in
      ScrollView {
        LazyVStack(alignment: .leading, spacing: 0, pinnedViews: .sectionHeaders) {
          ForEach(over.sections, id: \.self) { key in
            Color.clear.frame(height: 0).id(key)
            if let box = page.sections["\(over.id) \(key)"], let one = box.it {
              Section {
                ForEach(Array(one.rows.enumerated()), id: \.offset) { n, node in
                  if case .code = node { Tree(node: node).id("\(key)\n\(n)") } else { Tree(node: node).padding(.horizontal, 14).padding(.vertical, 5).id("\(key)\n\(n)") }
                }
                if one.head != nil, !one.rows.isEmpty { Color.clear.frame(height: 14) }
              } header: { if let head = one.head { Tree(node: head).padding(.horizontal, 14).padding(.vertical, 8).background(.bar) } }
            }
          }
        }
      }.task(id: over.goes) { await goes(to) }
    }.environment(\.wraps, true).environment(\.inside, over)
  }
  /// To the section where furb brings him, and in it to the line that is marked. How tall all before it is shows only as it is drawn.
  private func goes(_ to: ScrollViewProxy) async {
    guard over.goes.at > 0 else { return }
    let key = over.goes.key
    for n in 0..<12 {
      let lit = page.lit?()
      if lit == true { return }
      let at = page.sections["\(over.id) \(key)"]?.it?.rows.firstIndex { if case .code(let lines) = $0 { lines.contains { $0.how.fill == "mark" } } else { false } }
      if lit == nil, at != nil || n < 4 { to.scrollTo(at.map { "\(key)\n\($0)" } ?? key, anchor: .top) }
      try? await Task.sleep(for: .milliseconds(60))
      if Task.isCancelled { return }
    }
  }
}
/// A field inside of a view, with what its keys do beside it.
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
      if let keys = inside?.keys.filter({ $0.key == "enter" || $0.key == "esc" }) {
        HStack {
          Spacer()
          ForEach(keys.reversed(), id: \.self) { one in
            if one.key == "enter" { Button(one.does.prefix(1).uppercased() + one.does.dropFirst()) { does("enter") }.buttonStyle(.borderedProminent) } else { Button("Cancel") { does("esc") }.buttonStyle(.bordered).tint(.primary) }
          }
        }.controlSize(.small)
      }
    }.onAppear { text = said; writes = true }.onChange(of: writes) { if $1 { page.lets() } }.onChange(of: text) { if $1 != said { page.holds(inside?.id); page.says("fills", $1) } }
  }
  private func does(_ key: String) { page.holds(inside?.id); page.says("key", key) }
}
/// An image of the session, whose bytes come once.
struct Shot: View {
  let sha, name, on: String, size: CGSize
  @Environment(Page.self) private var page
  var body: some View {
    if let image = page.images[sha] {
      image.resizable().aspectRatio(contentMode: .fit).frame(maxWidth: min(size.width / 2, 620), maxHeight: min(size.height / 2, 420), alignment: .leading)
        .clipShape(.rect(cornerRadius: 10, style: .continuous)).overlay { RoundedRectangle(cornerRadius: 10, style: .continuous).strokeBorder(Color.line) }.help(name).modifier(Pressed(name: on)).accessibilityLabel(name)
    } else { Text(name).foregroundStyle(.secondary) }
  }
}
/// A table. Where its words do not fit beside each other, as on a phone or beside the changes, each row stands as a part of its own.
struct Cells: View {
  let rows: [[[Piece]]]
  @Environment(\.letters) private var letters
  @State private var wide: CGFloat?
  /// A column takes 16 letters, or its longest text.
  private var needs: CGFloat { rows[0].indices.reduce(0) { sum, at in sum + 20 + letters.words / 2 * CGFloat(min(16, rows.map { at < $0.count ? $0[at].text.count : 0 }.max()!)) } }
  private func small(_ n: Int) -> Bool { rows.allSatisfy { n >= $0.count || $0[n].text.count < 14 } }
  var body: some View {
    Group { if phone && rows.map({ $0.reduce(0) { $0 + $1.text.count } }).max()! > 42 || needs > wide ?? .infinity { stacked } else { grid } }.frame(maxWidth: .infinity, alignment: .leading).onGeometryChange(for: CGFloat.self) { $0.size.width } action: { wide = $0 }
  }
  private var grid: some View {
    Grid(alignment: .topLeading, horizontalSpacing: 20, verticalSpacing: 0) {
      ForEach(Array(rows.enumerated()), id: \.offset) { n, row in
        if n > 0 { Divider().gridCellUnsizedAxes(.horizontal) }
        GridRow {
          ForEach(Array(row.enumerated()), id: \.offset) { at, cell in
            Text(letters.past { Node.cells([Array(rows[..<n].joined() + row[..<at])]).count(letters.seeks) }.read(cell.trimmed, size: letters.words - (n == 0 ? 1.5 : 0.5), bold: n == 0, ink: n == 0 ? .dim : .words)).lineSpacing(3).textSelection(.enabled)
              .fixedSize(horizontal: small(at), vertical: true).frame(maxWidth: small(at) ? nil : .infinity, alignment: .leading).padding(.vertical, 8)
          }
        }
      }
    }
  }
  /// A cell behind the name of its column, where more than one could be meant.
  private func named(_ at: Int, _ cell: [Piece]) -> [Piece] { rows[0].count > 2 && at < rows[0].count ? [Piece(rows[0][at].text + "  ", "faint")] + cell : cell }
  private var stacked: some View {
    VStack(alignment: .leading, spacing: 0) {
      ForEach(Array(rows.dropFirst().enumerated()), id: \.offset) { n, row in
        if n > 0 { Divider() }
        VStack(alignment: .leading, spacing: 5) {
          HStack(alignment: .firstTextBaseline) {
            Text(letters.text(row.first ?? [], bold: true)).lineSpacing(3)
            Spacer(minLength: 12)
            ForEach(Array(row.enumerated().dropFirst().filter { small($0.offset) }), id: \.offset) { Text(letters.text(named($0, $1), ink: .dim)).monospacedDigit() }
          }
          ForEach(Array(row.enumerated().dropFirst().filter { !small($0.offset) }), id: \.offset) { Text(letters.text(named($0, $1), size: letters.words - 1, ink: .dim)).lineSpacing(3) }
        }.padding(.vertical, 11)
      }
    }.padding(.horizontal, 14).background(Color.wash, in: .rect(cornerRadius: 12))
  }
}

func copies(_ words: String) {
  #if os(macOS)
  NSPasteboard.general.clearContents(); NSPasteboard.general.setString(words, forType: .string)
  #else
  UIPasteboard.general.string = words
  #endif
}

#if os(macOS)
/// Words that a person marks over all their paragraphs, looks up and copies, as in every text of the system.
struct Words: NSViewRepresentable {
  let words: NSAttributedString
  var hugs = false, gutter: Gutter?
  @Environment(Page.self) private var page
  @Environment(\.inside) private var inside
  func makeNSView(context: Context) -> Paper { Paper(page) }
  func updateNSView(_ paper: Paper, context: Context) {
    paper.inside = inside?.id
    if paper.gutter != gutter { paper.gutter = gutter; if gutter?.rows.contains(where: { $0.fill == "mark" }) == true { page.lit = { [weak paper] in paper?.lit() } } }
    if paper.textStorage!.isEqual(to: words) { return }
    paper.sets(words)
    words.enumerateAttribute(.hit, in: NSRange(location: 0, length: words.length)) { yes, at, _ in if yes != nil { page.shows = { [weak paper] in paper?.shows(at) ?? false } } }
  }
  func sizeThatFits(_ proposal: ProposedViewSize, nsView paper: Paper, context: Context) -> CGSize? {
    let need = paper.needs(hugs ? .infinity : proposal.width ?? .infinity)
    return CGSize(width: hugs || proposal.width == nil || proposal.width == .infinity ? need.width : proposal.width!, height: need.height)
  }
}
final class Paper: NSTextView, NSTextViewDelegate {
  private weak var page: Page?
  var inside: String?
  var gutter: Gutter? { didSet { textContainer!.widthTracksTextView = gutter == nil; sizes = [:]; fits(); needsDisplay = true } }
  /// Where each line begins, the one under the mouse, and those over which he draws at their numbers.
  private var begins = [0], over: Int?, from: Int?, picks: ClosedRange<Int>?
  private var beside: CGFloat { (gutter?.wide ?? 0) + (gutter?.trail ?? 0) }
  convenience init(_ page: Page) {
    let store = NSTextStorage(), lays = NSLayoutManager(), room = NSTextContainer(size: NSSize(width: 0, height: CGFloat.greatestFiniteMagnitude))
    store.addLayoutManager(lays); lays.addTextContainer(room)
    self.init(frame: .zero, textContainer: room)
    self.page = page
    room.lineFragmentPadding = 0; room.widthTracksTextView = true; textContainerInset = .zero
    drawsBackground = false; isEditable = false; isSelectable = true; delegate = self
    linkTextAttributes = [.cursor: NSCursor.pointingHand]
    setContentHuggingPriority(.defaultLow, for: .horizontal)
    addTrackingArea(NSTrackingArea(rect: .zero, options: [.mouseMoved, .mouseEnteredAndExited, .activeInKeyWindow, .inVisibleRect], owner: self))
  }
  func sets(_ words: NSAttributedString) {
    textStorage!.setAttributedString(words); sizes = [:]; begins = [0]
    if gutter != nil { for (n, sign) in words.string.utf16.enumerated() where sign == 10 { begins.append(n + 1) } }
    needsDisplay = true
  }
  override var textContainerOrigin: NSPoint { NSPoint(x: gutter?.wide ?? 0, y: 0) }
  /// Another size needs all of it drawn anew: what was drawn before it stood in the old one.
  override func setFrameSize(_ size: NSSize) { let was = frame.size; super.setFrameSize(size); if size != was { fits(); needsDisplay = true } }
  private func fits() { if gutter != nil, frame.width > beside { textContainer!.size = NSSize(width: frame.width - beside, height: .greatestFiniteMagnitude) } }
  func needs(_ wide: CGFloat) -> CGSize {
    guard let room = textContainer, let lays = layoutManager else { return .zero }
    if let known = sizes[wide] { return known }
    // With no end to its width each line would count as wide as the room.
    let most = ceil(attributedString().size().width) + 1, had = room.size, own = max(min(wide - beside, most), 1)
    room.size = NSSize(width: own, height: .greatestFiniteMagnitude)
    lays.ensureLayout(for: room)
    let need = CGSize(width: own + beside, height: ceil(lays.usedRect(for: room).height))
    room.size = frame.width > beside ? NSSize(width: frame.width - beside, height: had.height) : had  // it was only asked, and stands as wide as before
    sizes[wide] = need
    return need
  }
  /// How large its words are in each width for which that was asked.
  var sizes: [CGFloat: CGSize] = [:]

  private func room(_ n: Int) -> NSRect {
    guard let lays = layoutManager, begins.indices.contains(n) else { return .zero }
    let ends = n + 1 < begins.count ? begins[n + 1] : textStorage!.length
    if ends <= begins[n] { let last = lays.extraLineFragmentRect; return NSRect(x: 0, y: last.minY, width: bounds.width, height: last.height) }
    let those = lays.glyphRange(forCharacterRange: NSRange(location: begins[n], length: ends - begins[n]), actualCharacterRange: nil)
    let first = lays.lineFragmentRect(forGlyphAt: those.location, effectiveRange: nil), last = lays.lineFragmentRect(forGlyphAt: max(NSMaxRange(those) - 1, those.location), effectiveRange: nil)
    return NSRect(x: 0, y: first.minY, width: bounds.width, height: last.maxY - first.minY)
  }
  private func line(_ y: CGFloat) -> Int {
    guard let lays = layoutManager, textStorage!.length > 0 else { return 0 }
    if y >= lays.extraLineFragmentRect.minY, lays.extraLineFragmentRect.height > 0 { return begins.count - 1 }
    let sign = lays.characterIndexForGlyph(at: lays.glyphIndex(for: NSPoint(x: 0, y: y), in: textContainer!))
    return max((begins.firstIndex { $0 > sign } ?? begins.count) - 1, 0)
  }
  override func draw(_ dirty: NSRect) {
    // All of its own comes before the words: behind them the system shows none of it.
    guard let gutter, gutter.rows.count == begins.count else { return super.draw(dirty) }
    let those = line(dirty.minY)...max(line(dirty.maxY), line(dirty.minY)), rooms = those.map { ($0, room($0)) }
    if gutter.wraps { for (n, place) in rooms { if let ink = picks?.contains(n) == true ? Ink.ember.withAlphaComponent(0.22) : Gutter.ground(gutter.rows[n].fill) { ink.setFill(); place.fill(using: .sourceOver) } } }
    for (n, place) in rooms {
      gutter.rows[n].sign.draw(at: NSPoint(x: gutter.trail, y: place.minY))
      if inside != nil, over == n, !gutter.rows[n].on.isEmpty {
        let plus = NSRect(x: gutter.trail, y: place.minY + 1, width: 17, height: 17)
        Ink.ember.setFill(); NSBezierPath(roundedRect: plus, xRadius: 5, yRadius: 5).fill()
        Ink.white.setFill(); NSRect(x: plus.midX - 4.5, y: plus.midY - 0.75, width: 9, height: 1.5).fill(); NSRect(x: plus.midX - 0.75, y: plus.midY - 4.5, width: 1.5, height: 9).fill()
      }
    }
    super.draw(dirty)
  }
  /// The line whose number stands at this place, where a press on it does something.
  private func number(_ event: NSEvent) -> Int? {
    let at = convert(event.locationInWindow, from: nil)
    guard let gutter, at.x >= 0, at.x < gutter.wide, bounds.contains(at), case let n = line(at.y), gutter.rows.indices.contains(n), !gutter.rows[n].on.isEmpty else { return nil }
    return n
  }
  override func mouseMoved(with event: NSEvent) {
    let now = number(event)
    if now != over { over = now; needsDisplay = true }
    if now != nil { NSCursor.pointingHand.set() } else { super.mouseMoved(with: event) }
  }
  override func mouseExited(with event: NSEvent) { if over != nil { over = nil; needsDisplay = true }; super.mouseExited(with: event) }
  override func mouseDown(with event: NSEvent) {
    guard let n = number(event) else { return super.mouseDown(with: event) }
    from = n; picks = n...n; needsDisplay = true
  }
  override func mouseDragged(with event: NSEvent) {
    guard let from else { return super.mouseDragged(with: event) }
    if inside != nil { let n = line(min(max(convert(event.locationInWindow, from: nil).y, 0), bounds.height - 1)); picks = min(from, n)...max(from, n); needsDisplay = true }
  }
  override func mouseUp(with event: NSEvent) {
    guard from != nil, let those = picks, let gutter else { return super.mouseUp(with: event) }
    from = nil; picks = nil; needsDisplay = true
    let first = gutter.rows[those.lowerBound].on, last = gutter.rows[those.upperBound].on
    if let inside, !last.isEmpty { page?.says("spans", inside, first, last) } else { page?.says("click", first) }
  }
  /// Words that he marked have the menu of the system, and a line that has one of its own that.
  override func menu(for event: NSEvent) -> NSMenu? {
    guard selectedRange().length == 0, let gutter, case let n = line(convert(event.locationInWindow, from: nil).y), gutter.rows.indices.contains(n), !gutter.rows[n].on.isEmpty else { return super.menu(for: event) }
    page?.holds(inside); page?.says("menu", gutter.rows[n].on, 0, 0)
    return nil
  }
  /// Whether the line that is marked stands on the screen, to which it goes. Nothing when none is.
  func lit() -> Bool? {
    guard window != nil, let n = gutter?.rows.firstIndex(where: { $0.fill == "mark" }), begins.indices.contains(n) else { return nil }
    return shows(NSRange(location: begins[n], length: 0))
  }
  func textView(_ view: NSTextView, clickedOnLink link: Any, at place: Int) -> Bool {
    guard let to = link as? URL else { return false }
    if let name = to.press { page?.presses(name, in: inside) } else { NSWorkspace.shared.open(to) }
    return true
  }
  /// Brings some of its words onto the screen, with room around them.
  func shows(_ at: NSRange) -> Bool {
    guard window != nil, let room = textContainer, let lays = layoutManager, NSMaxRange(at) <= textStorage!.length else { return false }
    let place = lays.boundingRect(forGlyphRange: lays.glyphRange(forCharacterRange: at, actualCharacterRange: nil), in: room).offsetBy(dx: textContainerOrigin.x, dy: 0)
    var stands = true, around = enclosingScrollView
    // A view scrolls only the one right around it, which here moves a long line sideways.
    while let one = around, let all = one.documentView {
      let clip = one.contentView, off = one.contentInsets, here = convert(place, to: all)
      let free = NSRect(x: clip.bounds.minX + off.left, y: clip.bounds.minY + off.top, width: clip.bounds.width - off.left - off.right, height: clip.bounds.height - off.top - off.bottom)
      if !free.contains(here) {
        stands = false
        let to = NSPoint(x: here.minX < free.minX || here.maxX > free.maxX ? here.midX - free.width / 2 - off.left : clip.bounds.minX, y: here.minY < free.minY || here.maxY > free.maxY ? here.midY - free.height / 2 - off.top : clip.bounds.minY)
        clip.scroll(to: clip.constrainBoundsRect(NSRect(origin: to, size: clip.bounds.size)).origin); one.reflectScrolledClipView(clip)
      }
      around = one.superview?.enclosingScrollView
    }
    return stands
  }
  override func scrollWheel(with event: NSEvent) { nextResponder?.scrollWheel(with: event) }
}
#else
struct Words: UIViewRepresentable {
  let words: NSAttributedString
  var hugs = false, gutter: Gutter?
  @Environment(Page.self) private var page
  func makeCoordinator() -> Hand { Hand(page) }
  func makeUIView(context: Context) -> UITextView {
    let paper = UITextView()
    paper.isEditable = false; paper.isScrollEnabled = false; paper.backgroundColor = nil; paper.textContainerInset = .zero; paper.textContainer.lineFragmentPadding = 0; paper.linkTextAttributes = [:]; paper.delegate = context.coordinator
    paper.setContentCompressionResistancePriority(.defaultLow, for: .horizontal)
    return paper
  }
  func updateUIView(_ paper: UITextView, context: Context) { if !paper.attributedText.isEqual(to: words) { paper.attributedText = words } }
  func sizeThatFits(_ proposal: ProposedViewSize, uiView paper: UITextView, context: Context) -> CGSize? {
    let need = paper.sizeThatFits(CGSize(width: hugs ? .infinity : proposal.width ?? .infinity, height: .infinity))
    return CGSize(width: hugs || proposal.width == nil || proposal.width == .infinity ? ceil(need.width) : proposal.width!, height: ceil(need.height))
  }
  final class Hand: NSObject, UITextViewDelegate {
    let page: Page
    init(_ page: Page) { self.page = page }
    func textView(_ view: UITextView, primaryActionFor item: UITextItem, defaultAction: UIAction) -> UIAction? {
      if case .link(let to) = item.content, let name = to.press { return UIAction { [page] _ in page.says("click", name) } }
      return defaultAction
    }
  }
}
#endif
