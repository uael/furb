import AppKit
import SwiftUI

struct SessionWindow: View {
  @Environment(Page.self) private var page
  @Environment(\.openWindow) private var opens
  @AppStorage("beside") private var beside = true
  @AppStorage("pane") private var pane = 560.0
  private var list: Over? { page.over.last { $0.list } }
  private var instead: Over? { page.over.last { !$0.list && $0.those == nil && $0.room && !$0.beside && ($0.body != nil || !$0.sections.isEmpty) } }
  var body: some View {
    NavigationSplitView {
      Side().navigationSplitViewColumnWidth(min: 200, ideal: 262, max: 420)
        .toolbar { ToolbarItem { Button("New session", systemImage: "square.and.pencil") { page.says("click", "orders /new") }.help("New session  ⌘N") } }
    } detail: {
      GeometryReader { room in
        // Where both do not fit beside each other, the talk waits until he closes the other one.
        let alone = room.size.width < 740, wide = min(max(pane, 340), max(room.size.width - 400, 340))
        HStack(spacing: 0) {
          if page.pane == nil || !alone { if let instead { Instead(over: instead) } else { Detail() } }
          if let one = page.pane {
            if !alone { Edge(wide: $pane, now: wide) }
            Pane(over: one).id(one.id).frame(width: alone ? room.size.width : wide)
          }
        }.modifier(Drops())
      }.navigationTitle(instead?.name ?? (page.head.name.isEmpty ? "New session" : page.head.name)).navigationSubtitle(instead?.head.text ?? page.head.folder)
    }
    .inspector(isPresented: Binding(get: { page.pane == nil && beside }, set: { if page.pane == nil { beside = $0 } })) {
      Aside().inspectorColumnWidth(min: 220, ideal: 260, max: 420)
        .toolbar { ToolbarItem { Button("What stands beside it", systemImage: "sidebar.trailing") { if let pane = page.pane { page.says("leaves", pane.id) } else { beside.toggle() } }.help(beside ? "Hide what stands beside the talk" : "Show what stands beside the talk") } }
    }
    .toolbar {
      ToolbarItemGroup(placement: .navigation) {
        Button("Back", systemImage: "chevron.left") { page.says("click", "back") }.disabled(!page.head.back && instead == nil).help("Back  ⌘[")
        Button("Forward", systemImage: "chevron.right") { page.says("click", "ahead") }.disabled(!page.head.ahead).help("Forward  ⌘]")
      }
      ToolbarItem(placement: .primaryAction) { Button("Go to", systemImage: "magnifyingglass") { page.says("key", "ctrl+p") }.help("Go to a session or a command  ⌘K") }
    }
    .overlay { if let list { Panel(over: list).id(list.id) } }
    .overlay { if let ended = page.ended { Ended(why: ended) } }
    .background { MenuAt(over: page.over.last { $0.those != nil }) }
  }
}
private struct Edge: View {
  @Binding var wide: Double
  let now: CGFloat
  @State private var began: CGFloat?
  var body: some View {
    Divider().ignoresSafeArea().overlay {
      Color.clear.frame(width: 9).contentShape(.rect).pointerStyle(.columnResize)
        .gesture(DragGesture(minimumDistance: 1, coordinateSpace: .global).onChanged { let from = began ?? now; began = from; wide = from - $0.translation.width }.onEnded { _ in began = nil })
    }.zIndex(1)
  }
}
private struct Ended: View {
  let why: String
  @Environment(Page.self) private var page
  var body: some View {
    VStack(spacing: 12) {
      Image(systemName: "bolt.slash").font(.largeTitle).foregroundStyle(.secondary).accessibilityHidden(true)
      Text("This window lost furb").font(.headline)
      Text(why).foregroundStyle(.secondary).multilineTextAlignment(.center).textSelection(.enabled).lineLimit(8)
      Button("Open it again") { page.again?() }.buttonStyle(.borderedProminent)
    }.padding(28).frame(maxWidth: 440).glassEffect(.regular, in: .rect(cornerRadius: 22, style: .continuous))
  }
}

struct Side: View {
  @Environment(Page.self) private var page
  var body: some View {
    TimelineView(.everyMinute) { now in
      List(selection: Binding<String?>(get: { page.head.id }, set: { if let to = $0, to != page.head.id { page.says("click", "near \(to)"); DispatchQueue.main.async { page.takesKeys?() } } })) {
        ForEach(page.projects) { project in
          Section(isExpanded: Binding(get: { !project.shut }, set: { _ in page.says("click", "project \(project.id)") })) {
            ForEach(project.rows) { place in if let box = page.sessions[place.id] { SessionRow(box: box, id: place.id, deep: place.deep, now: now.date).tag(place.id) } }
          } header: { Text(project.name).help(project.folder) }
        }
      }.listStyle(.sidebar)
    }.safeAreaInset(edge: .bottom) { if let own = page.accounts.first(where: \.own), !own.limits.isEmpty { Used(account: own) } }
  }
}
private struct SessionRow: View {
  let box: Box<Session>, id: String, deep: Int, now: Date
  @Environment(Page.self) private var page
  var body: some View {
    let one = box.it, quiet = one.how == "paused" || one.how == "ended"
    HStack(alignment: .top, spacing: 7) {
      Stands(how: one.how, unread: one.unread).frame(width: 16, height: 16)
      VStack(alignment: .leading, spacing: 1) {
        HStack(alignment: .firstTextBaseline, spacing: 4) {
          Text(one.name).lineLimit(1).fontWeight(one.how == "asks" || one.unread && !quiet ? .semibold : .regular)
          if one.pinned { Image(systemName: "pin.fill").font(.system(size: 8)).foregroundStyle(.tertiary) }
          Spacer(minLength: 4)
          if one.at > 0 { Text(ago(one.at, now)).font(.system(size: 11)).monospacedDigit().foregroundStyle(.tertiary) }
        }
        if !one.says.isEmpty, one.says != one.how { Text(one.says.replacing("`", with: "")).font(.system(size: 11)).foregroundStyle(.secondary).lineLimit(one.how == "asks" ? 2 : 1) }
      }
    }.padding(.leading, CGFloat(deep) * 14).padding(.vertical, 2).foregroundStyle(quiet ? .secondary : .primary).help(one.says)
      .overlay { RightPress { page.says("menu", "near \(id)", 0, 0) } }
  }
}
/// What stands beside the talk: the work as kits tell it, the accounts, and what fills the context.
private struct Aside: View {
  @Environment(Page.self) private var page
  @Environment(\.letters) private var letters
  var body: some View {
    ScrollView {
      VStack(alignment: .leading, spacing: 22) {
        if let work = page.beside.work { Tree(node: work) }
        let some = page.accounts.filter { !$0.limits.isEmpty }
        if !some.isEmpty { VStack(alignment: .leading, spacing: 10) { Text("Accounts").fontWeight(.semibold); ForEach(some, id: \.self) { Left(account: $0) } } }
        if page.beside.used > 0 { context }
      }.environment(\.letters, Letters(words: 13, code: 11.5)).font(.system(size: 12)).padding(16).frame(maxWidth: .infinity, alignment: .leading)
    }
  }
  private var context: some View {
    let beside = page.beside, of = max(beside.of, beside.used)
    return VStack(alignment: .leading, spacing: 8) {
      HStack { Text("Context").fontWeight(.semibold); Spacer(); if let full = beside.full { Text("\(Int(full * 100)) % of \(beside.of.formatted(.number.notation(.compactName)))").foregroundStyle(.secondary).monospacedDigit() } }
      GeometryReader { room in HStack(spacing: 1) { ForEach(beside.kinds, id: \.name) { Rectangle().fill(Color(look: $0.look)).frame(width: max(1, room.size.width * $0.size / of)) }; Rectangle().fill(Color.primary.opacity(0.08)) } }.frame(height: 8).clipShape(.capsule)
      ForEach(beside.kinds, id: \.name) { one in Button { page.says("click", "kind \(one.name)") } label: { HStack(spacing: 7) { Circle().fill(Color(look: one.look)).frame(width: 7, height: 7); Text(one.name); Spacer(); Text(one.size.formatted(.number.notation(.compactName))).foregroundStyle(.secondary).monospacedDigit() }.contentShape(.rect) }.buttonStyle(.plain).help("Read it") }
      if let cost = beside.cost { Tree(node: cost) }
      Button("Read all of it") { page.says("click", "orders /context") }.controlSize(.small)
    }
  }
}
private struct Left: View {
  let account: Account
  var body: some View {
    VStack(alignment: .leading, spacing: 5) {
      Text(account.name).foregroundStyle(account.own ? .primary : .secondary)
      ForEach(account.limits, id: \.name) { one in
        HStack(spacing: 8) { Text(one.name).foregroundStyle(.secondary).frame(width: 56, alignment: .leading).lineLimit(1); ProgressView(value: min(max(one.used, 0), 1)).tint(one.used > 0.9 ? .red : .secondary); Text("\(Int(one.used * 100)) %").foregroundStyle(.secondary).monospacedDigit().frame(width: 42, alignment: .trailing) }
          .controlSize(.small).help(one.until > 0 ? "It opens again \(Date(timeIntervalSince1970: one.until).formatted(date: .abbreviated, time: .shortened))" : "")
      }
    }
  }
}
private struct Used: View {
  let account: Account
  @Environment(Page.self) private var page
  var body: some View {
    let share = account.limits.map(\.used).max()!
    Button { page.says("click", "orders /usage") } label: {
      VStack(alignment: .leading, spacing: 5) {
        HStack { Text(account.name).lineLimit(1); Spacer(); Text("\(Int(share * 100)) % used").foregroundStyle(.secondary).monospacedDigit() }.font(.system(size: 11))
        ProgressView(value: min(max(share, 0), 1)).controlSize(.small).tint(share > 0.9 ? .red : .secondary)
      }.contentShape(.rect)
    }.buttonStyle(.plain).padding(.horizontal, 16).padding(.vertical, 12).help("What your accounts have left")
  }
}

/// The talk, with the place where he writes over its end.
struct Detail: View {
  @Environment(Page.self) private var page
  @State private var place = ScrollPosition(edge: .bottom)
  @State private var reads = Reads()
  /// To where furb brings him. What is new or found stands in the middle of its rows, so whether that is the end shows only once it stands there.
  private func goes(_ to: Talk.Goes) {
    reads.follows = to.key.isEmpty || !page.talk.rows.contains(to.key); reads.led = !reads.follows
    if reads.follows { return place.scrollTo(edge: .bottom) }
    let anchor = to.how == "top" ? UnitPoint.top : to.how == "hit" ? .center : .bottom
    place.scrollTo(id: to.key, anchor: anchor)
    Task {
      // How tall the rows on the way are shows only as they are drawn, and what he seeks can stand anywhere in a tall one.
      for _ in 0..<8 where !reads.moves && page.talk.goes == to {
        try? await Task.sleep(for: .milliseconds(50))
        if to.how != "hit" || page.shows == nil { place.scrollTo(id: to.key, anchor: anchor) } else if page.shows!() { break }
      }
      if page.talk.goes == to { reads.led = false; if !reads.moves { reads.follows = reads.ends } }
    }
  }
  var body: some View {
    GeometryReader { room in
      ScrollView {
        TalkRows().frame(maxWidth: 760).padding(.horizontal, 28).padding(.top, 18).padding(.bottom, 20).frame(maxWidth: .infinity).background(Ground(reads: reads))
      }.id(page.head.id)
        .defaultScrollAnchor(.bottom).scrollPosition($place)
        .onScrollPhaseChange { _, now in reads.moves = now == .tracking || now == .interacting || now == .decelerating }
        .onScrollGeometryChange(for: [CGFloat].self) { [$0.contentSize.height, $0.containerSize.height, $0.contentOffset.y, $0.contentInsets.top, $0.contentSize.width] } action: { was, now in
          reads.stood = now
          if reads.moves { reads.follows = reads.ends } else if !reads.follows, !reads.led { reads.rests("ends") { if !reads.moves, !reads.led { reads.follows = reads.ends } } } else if reads.follows, was[0] != now[0] || was[1] != now[1] { place.scrollTo(edge: .bottom) }
          reads.stands()
        }
        .onChange(of: page.talk.goes) { goes($1) }
        .onScrollTargetVisibilityChange(idType: String.self, threshold: 0.1) { seen in
          let rows = page.talk.rows, those = rows.indices.filter { seen.contains(rows[$0]) }
          if page.talk.more, let first = those.first, first < 20 { page.says("older") }
          if let last = those.last { let id = page.head.id; reads.rests("sees") { if id == page.head.id { page.says("sees", reads.follows || last == rows.count - 1 ? "" : rows[last]) } } }
        }
        .scrollEdgeEffectStyle(.hard, for: .top)
        .overlay(alignment: .topTrailing) { if let finds = page.finds { Finds(over: finds).padding(.horizontal, 20).padding(.top, 10) } }
        .safeAreaBar(edge: .bottom) { Foot(high: room.size.height * 0.8).frame(maxWidth: 760).padding(.horizontal, 28).padding(.bottom, 16).frame(maxWidth: .infinity) }
    }
  }
}
/// Where he stands in the talk. The first line at its upper edge that is still there keeps its place, whatever changes above it, and at another width. No row can lead: one can be taller than the window.
@MainActor private final class Reads {
  /// Whether he reads the end, which then stays in sight, whether his hand moves the page, and whether furb still brings him somewhere.
  var follows = true, moves = false, led = false
  /// How high the page is and the window on it, how far down that stands, how much of it a bar covers, and how wide it is.
  var stood: [CGFloat] = []
  weak var ground: NSView?
  private struct Line { weak var paper: Paper?; let at: Int; var off: CGFloat = 0 }
  private var lines: [Line] = [], waits: [String: Task<Void, Never>] = [:]
  var ends: Bool { stood.isEmpty || stood[2] + stood[3] + stood[1] > stood[0] - 40 }
  /// Does this once the page stood for a moment: one that gets shorter is cut at its foot for a frame, before `leads` brings it back.
  func rests(_ what: String, _ does: @escaping () -> Void) { waits[what]?.cancel(); waits[what] = Task { try? await Task.sleep(for: .milliseconds(60)); if !Task.isCancelled { does() } } }
  /// While the page is not laid out in its new size, the lines of before stay, by which `leads` moves it.
  func stands() {
    if follows { lines = [] }
    guard !follows, stood.count > 4, let ground, let view = ground.enclosingScrollView, abs(ground.bounds.height - stood[0]) < 1, abs(ground.bounds.width - stood[4]) < 1 else { return }
    let edge = edge(view)
    func papers(_ view: NSView) -> [Paper] { (view as? Paper).map { [$0] } ?? view.subviews.flatMap(papers) }
    lines = papers(view.documentView!).map { ($0, $0.convert($0.bounds, to: ground)) }.filter { $1.maxY > edge + 4 && !$0.string.isEmpty }.sorted { $0.1.minY < $1.1.minY }.prefix(6).map { paper, room in
      var one = Line(paper: paper, at: paper.characterIndexForInsertion(at: paper.convert(NSPoint(x: room.minX + 1, y: max(edge, room.minY) + 4), from: ground)))
      one.off = high(one) - edge
      return one
    }
  }
  func leads() {
    guard !follows, let view = ground?.enclosingScrollView, let line = lines.first(where: { $0.paper?.window != nil }) else { return }
    var room = view.contentView.bounds; room.origin.y += high(line) - line.off - edge(view)
    view.contentView.scroll(to: view.contentView.constrainBoundsRect(room).origin); view.reflectScrolledClipView(view.contentView)
    stands()
  }
  private func edge(_ view: NSScrollView) -> CGFloat { ground!.convert(view.contentView.bounds.origin, from: view.contentView).y + view.contentInsets.top }
  private func high(_ line: Line) -> CGFloat {
    let paper = line.paper!, lays = paper.layoutManager!
    return paper.convert(lays.lineFragmentRect(forGlyphAt: lays.glyphIndexForCharacter(at: min(line.at, paper.string.utf16.count - 1)), effectiveRange: nil).origin, to: ground).y
  }
}
/// Counts as the page does, from its top. It is laid out after all texts, and before anything is drawn.
private struct Ground: NSViewRepresentable {
  final class Plain: NSView {
    weak var reads: Reads?
    private var had = NSSize.zero
    override var isFlipped: Bool { true }
    override func viewDidMoveToWindow() { if window != nil { reads?.ground = self } }
    override func layout() { super.layout(); if bounds.size != had { had = bounds.size; reads?.leads() } }
  }
  let reads: Reads
  func makeNSView(context: Context) -> Plain { let one = Plain(); one.reads = reads; return one }
  func updateNSView(_: Plain, context: Context) {}
}
private struct Finds: View {
  let over: Over
  private var finds: [String] { over.finds ?? ["", ""] }
  @Environment(Page.self) private var page
  @State private var sought = ""
  @FocusState private var writes: Bool
  var body: some View {
    HStack(spacing: 10) {
      Image(systemName: "magnifyingglass").foregroundStyle(.secondary)
      TextField("Find in this session", text: $sought).textFieldStyle(.plain).focused($writes).frame(width: 200)
        .onKeyPress(keys: [.return]) { page.seeks(older: !$0.modifiers.contains(.shift)); return .handled }
        .onExitCommand { ends() }
      if !finds[1].isEmpty { Text(finds[1]).font(.system(size: 12)).foregroundStyle(.secondary).monospacedDigit().lineLimit(1) }
      Button("Older", systemImage: "chevron.up") { page.seeks(older: true) }.help("Older  ↩"); Button("Newer", systemImage: "chevron.down") { page.seeks(older: false) }.help("Newer  ⇧↩")
      Button("Done", systemImage: "xmark") { ends() }.help("Done  esc")
    }.labelStyle(.iconOnly).buttonStyle(.borderless).padding(.horizontal, 14).frame(height: 38).glassEffect(.regular, in: .capsule)
      .onAppear { sought = finds[0]; writes = true; page.takesFind = { page.says("holds", over.id); writes = true } }
      .onChange(of: sought) { if $1 != finds[0] { page.says("holds", over.id); page.says("seeks", $1) } }
      .onChange(of: writes) { if $1 { page.says("holds", over.id) } }
      .onDisappear { page.takesFind = nil; page.takesKeys?() }
  }
  private func ends() { page.says("holds", over.id); page.says("key", "esc") }
}
struct Instead: View {
  let over: Over
  @Environment(Page.self) private var page
  var body: some View {
    Group { if let body = over.body { ScrollView { Tree(node: body).frame(maxWidth: 760).padding(28).frame(maxWidth: .infinity) } } else { Sections(over: over).contentMargins(.vertical, 20, for: .scrollContent).frame(maxWidth: 800) } }.frame(maxWidth: .infinity).scrollEdgeEffectStyle(.hard, for: .top)
      .overlay(alignment: .topTrailing) { if over.finds != nil { Finds(over: over).padding(.horizontal, 20).padding(.top, 10) } }
      .onExitCommand { page.says("key", "esc") }
      .safeAreaBar(edge: .bottom) { Keys(over: over).padding(12).frame(maxWidth: .infinity, alignment: .trailing) }
  }
}
/// What stands beside the talk in place of the work, such as what changed or a file.
struct Pane: View {
  let over: Over
  @Environment(Page.self) private var page
  @Environment(\.letters) private var letters
  var body: some View {
    Sections(over: over).scrollEdgeEffectStyle(.hard, for: .top)
      .safeAreaBar(edge: .top) {
        HStack(spacing: 10) {
          VStack(alignment: .leading, spacing: 1) { Text(over.name).fontWeight(.semibold); Text(letters.text(over.head, size: letters.words - 2, ink: .dim)).lineLimit(1).truncationMode(.middle) }
          Spacer(); Button("Close", systemImage: "xmark") { page.says("leaves", over.id) }.labelStyle(.iconOnly).buttonStyle(.borderless).foregroundStyle(.secondary).help("Close  esc")
        }.padding(.horizontal, 14).padding(.vertical, 8)
      }
      .safeAreaBar(edge: .bottom) { if !over.writes, !over.keys.isEmpty { Keys(over: over).padding(12).frame(maxWidth: .infinity, alignment: .trailing) } }
      .onExitCommand { page.says("leaves", over.id) }
  }
}

/// Where he writes. A question stands right above his words, since these can be its answer.
/// What stands over the place where he writes. Glass as low as this turns dark over a grey message, also in a light window.
private struct Told: ViewModifier {
  func body(content: Content) -> some View { content.background(.thickMaterial, in: .rect(cornerRadius: 14, style: .continuous)).overlay { RoundedRectangle(cornerRadius: 14, style: .continuous).strokeBorder(Color.line) } }
}
struct Foot: View {
  let high: CGFloat
  @Environment(Page.self) private var page
  @Environment(\.letters) private var letters
  private var works: Bool { ["works", "waits"].contains(page.sessions[page.head.id]?.it.how ?? "") }
  var body: some View {
    VStack(alignment: .leading, spacing: 10) {
      ForEach(page.over.filter { !$0.list && $0.those == nil && !$0.room && $0.finds == nil }, id: \.id) { over in if let body = over.body { Tree(node: body.bare).padding(.horizontal, 14).padding(.vertical, 10).modifier(Told()) } }
      ForEach(Array(page.notices.enumerated()), id: \.offset) { Text(letters.text($1, size: letters.words - 1)).textSelection(.enabled).padding(.horizontal, 14).padding(.vertical, 8).modifier(Told()) }
      if !page.answered.isEmpty { Text(letters.text(page.answered, size: letters.words - 1)).padding(.horizontal, 14) }
      VStack(alignment: .leading, spacing: 0) {
        if let card = page.card {
          let who = HStack(spacing: 7) {
            Stands(how: "asks", unread: false); Text("\(card.who) asks you").fontWeight(.semibold); Text(card.waits.text.trimmingCharacters(in: .whitespaces)).foregroundStyle(.tertiary).monospacedDigit()
            if card.count > 1 { Text("1 of \(card.count)").foregroundStyle(.secondary) }
          }.lineLimit(1)
          let ways = HStack(spacing: 7) {
            if card.from != page.head.id {
              if card.free, !page.draft.text.isEmpty { Button("Answer with your words") { page.says("key", "tab") }.buttonStyle(.bordered).tint(.primary).controlSize(.small) }
              Button("Go there") { page.says("click", "near \(card.from)") }.buttonStyle(.bordered).tint(.primary).controlSize(.small)
            }
          }
          ViewThatFits(in: .horizontal) { HStack { who; Spacer(); ways }; VStack(alignment: .leading, spacing: 8) { who; ways } }.font(.system(size: 12)).padding(.bottom, 12)
          ViewThatFits(in: .vertical) { Ask(card: card); ScrollView { Ask(card: card) } }.frame(maxHeight: high, alignment: .top).fixedSize(horizontal: false, vertical: true).padding(.bottom, 14)
        }
        if !page.draft.names.isEmpty { Names().padding(.bottom, 10) }
        Field().padding(.bottom, 11)
        bar
      }.padding(.horizontal, 16).padding(.top, 14).padding(.bottom, 11).glassEffect(.regular, in: .rect(cornerRadius: 22, style: .continuous))
    }
  }
  private var bar: some View {
    HStack(spacing: 14) {
      Button("Add a file", systemImage: "plus", action: adds).labelStyle(.iconOnly).help("Add a file or a picture")
      if !page.head.model.isEmpty {
        Button { page.says("click", "view model") } label: { Text(page.head.model).contentShape(.rect) }.help("Change the model  ⇧⌘M")
        if !page.head.effort.isEmpty { Button { page.says("key", "f3") } label: { Text(page.head.effort).foregroundStyle(.tertiary).contentShape(.rect) }.padding(.leading, -8).help("How much it thinks  ⇧⌘E") }
      }
      if page.draft.python { Text("Python").font(.system(size: 11, weight: .medium)).padding(.horizontal, 7).padding(.vertical, 2).background(Color.wash, in: .capsule) }
      Spacer()
      ViewThatFits(in: .horizontal) { stands(page.head.stands); stands(Array(page.head.stands.prefix(2))); Color.clear.frame(width: 0, height: 0) }.layoutPriority(-1)
      if let full = page.beside.full { Button { page.says("click", "orders /context") } label: { HStack(spacing: 4) { Full(of: full); Text("\(Int(full * 100)) %").font(.system(size: 11)).monospacedDigit() }.contentShape(.rect) }.help("How full the context of this session is") }
      if let card = page.card, card.submits, page.draft.text.isEmpty { Button("Answer") { page.says("click", "submits") }.buttonStyle(.borderedProminent).disabled(!card.ready) }
      else if ["answer", "words"].contains(page.draft.does), !page.draft.text.isEmpty { Button("Answer") { page.says("key", "enter") }.buttonStyle(.borderedProminent) }
      else if works && page.draft.text.isEmpty { Button("Stop", systemImage: "stop.circle.fill") { page.says("click", "orders /stop") }.labelStyle(.iconOnly).font(.system(size: 24)).foregroundStyle(.primary).help("Stop  ⌘.") }
      else { Button("Send", systemImage: "arrow.up.circle.fill") { page.says("key", "enter") }.labelStyle(.iconOnly).font(.system(size: 24)).foregroundStyle(page.draft.text.isEmpty ? AnyShapeStyle(.quaternary) : AnyShapeStyle(.tint)).disabled(page.draft.text.isEmpty).help("Send  ↩") }
    }.buttonStyle(.plain).foregroundStyle(.secondary).font(.system(size: 12.5))
  }
  private func stands(_ those: [Piece]) -> some View { HStack(spacing: 10) { Facts(pieces: those, size: 12.5) }.fixedSize() }
  private func adds() {
    let asks = NSOpenPanel(); asks.allowsMultipleSelection = true; asks.canChooseDirectories = true
    if asks.runModal() == .OK { page.brings(asks.urls.map(\.path)) }
  }
}
private struct Names: View {
  @Environment(Page.self) private var page
  var body: some View {
    let sign = page.draft.text.first == "/" ? "/" : ""
    ScrollViewReader { to in
      ScrollView {
        LazyVStack(spacing: 0) {
          ForEach(Array(page.draft.names.enumerated()), id: \.offset) { n, one in
            Button { page.says("click", "take \(one.name)" + (one.what.hasPrefix("session of ") ? " \(one.what)" : "")) } label: {
              HStack(spacing: 10) { Text(sign + one.name).fontWeight(.medium).lineLimit(1).truncationMode(.middle).layoutPriority(1); Text(one.what).foregroundStyle(.secondary).lineLimit(1); Spacer(minLength: 0) }
                .font(.system(size: 13)).padding(.horizontal, 9).frame(height: 26).contentShape(.rect).background(n == page.draft.lit ? AnyShapeStyle(.tint.opacity(0.18)) : AnyShapeStyle(.clear), in: .rect(cornerRadius: 7, style: .continuous))
            }.buttonStyle(.plain).id(n)
          }
        }
      }.frame(height: CGFloat(min(page.draft.names.count, 8)) * 26).onChange(of: page.draft.lit) { to.scrollTo($1) }
    }
  }
}

/// A list over the window with its search, as Spotlight has it.
struct Panel: View {
  let over: Over
  @Environment(Page.self) private var page
  @State private var sought = ""
  @State private var tall: CGFloat = 0
  @FocusState private var writes: Bool
  var body: some View {
    let all = page.lists[over.id] ?? []
    ZStack(alignment: .top) {
      Color.black.opacity(0.12).ignoresSafeArea().onTapGesture { page.says("key", "esc") }
      VStack(spacing: 0) {
        HStack(spacing: 10) {
          Image(systemName: over.field == nil ? "magnifyingglass" : "pencil").foregroundStyle(.secondary)
          if let field = over.field, field.hidden { SecureField(field.says, text: $sought).focused($writes) } else { TextField(over.field?.says ?? (over.hint.isEmpty ? over.name : over.hint), text: $sought).focused($writes) }
          if !over.counts.isEmpty { Text(over.counts.text.trimmingCharacters(in: .whitespaces)).font(.system(size: 12)).foregroundStyle(.secondary).monospacedDigit() }
        }.textFieldStyle(.plain).font(.system(size: 17)).padding(.horizontal, 16).frame(height: 50)
          .onSubmit { page.says("key", "enter") }.onExitCommand { page.says("key", "esc") }
          .onKeyPress(.upArrow) { page.says("key", "up"); return .handled }.onKeyPress(.downArrow) { page.says("key", "down"); return .handled }.onKeyPress(.tab) { page.says("key", "tab"); return .handled }
        Divider()
        if let those = over.field?.those, !those.isEmpty { choices(those) }
        // It keeps its height while he seeks, so what stands below the rows stays under his hand.
        Group { if all.isEmpty { Text(over.empty.prefix(1).uppercased() + over.empty.dropFirst()).foregroundStyle(.secondary).multilineTextAlignment(.center).padding(24).frame(maxWidth: .infinity) } else { rows(all) } }
          .frame(minHeight: tall, alignment: .top).onGeometryChange(for: CGFloat.self) { $0.size.height } action: { tall = max(tall, $0) }
        Keys(over: over).padding(.horizontal, 14).padding(.vertical, 9)
      }.frame(width: 620).background(.ultraThickMaterial, in: .rect(cornerRadius: 20, style: .continuous)).overlay { RoundedRectangle(cornerRadius: 20, style: .continuous).strokeBorder(Color.line) }.shadow(color: .black.opacity(0.25), radius: 30, y: 12).padding(.top, 70)
    }.onAppear { sought = over.field?.text ?? over.sought; writes = true }.onChange(of: writes) { if $1 { page.lets() } }
      .onChange(of: sought) { if $1 != (over.field?.text ?? over.sought) { page.says(over.field == nil ? "seeks" : "fills", $1) } }
      .onChange(of: over.field?.says) { sought = over.field?.text ?? over.sought }
      .onDisappear { page.takesKeys?() }
  }
  private func choices(_ those: [String]) -> some View {
    HStack { ForEach(Array(those.enumerated()), id: \.offset) { n, one in Button(one) { page.says("click", "field \(n)") }.buttonStyle(.bordered).tint(n == over.field?.pick ? .ember : nil) }; Spacer() }.padding(.horizontal, 16).padding(.vertical, 10)
  }
  private func rows(_ all: [Item]) -> some View {
    ScrollViewReader { to in
      // Few stand as high as they are. Many are drawn only where he sees them.
      Group { if all.count <= 12 { ViewThatFits(in: .vertical) { VStack(alignment: .leading, spacing: 0) { those(all) }.padding(.bottom, 6); ScrollView { VStack(alignment: .leading, spacing: 0) { those(all) } } }.frame(maxHeight: 420, alignment: .top).fixedSize(horizontal: false, vertical: true) } else { ScrollView { LazyVStack(alignment: .leading, spacing: 0) { those(all) }.padding(.bottom, 6) }.frame(height: 420) } }
        .padding(.horizontal, 8).onChange(of: over.at) { to.scrollTo($1) }
    }
  }
  private func those(_ all: [Item]) -> some View {
          ForEach(Array(all.enumerated()), id: \.offset) { n, one in
            if one.name.isEmpty { Text(one.left.text.trimmingCharacters(in: .whitespaces)).font(.system(size: 11, weight: .semibold)).foregroundStyle(.secondary).padding(.horizontal, 10).padding(.top, n == 0 ? 6 : 14).padding(.bottom, 4) } else { ItemRow(item: one, on: one.name == over.at, under: one.name == over.at ? over.under : nil).id(one.name) }
          }
  }
}
private struct ItemRow: View {
  let item: Item, on: Bool, under: Node?
  @Environment(Page.self) private var page
  @Environment(\.letters) private var letters
  @State private var over = false
  var body: some View {
    let (left, far) = item.left.sides, right = far + item.right.filter { !$0.text.contains(/⌃|\bf\d/) }
    VStack(alignment: .leading, spacing: 6) {
      HStack(spacing: 8) {
        ForEach(left.filter { $0.icon != nil }, id: \.self) { Sign(piece: $0) }
        Text(letters.text(left.filter { $0.icon == nil }.close, size: 13)).lineLimit(1); Spacer(minLength: 8)
        Text(letters.text(right.trimmed, size: 12, ink: .dim)).lineLimit(1).monospacedDigit()
      }.frame(minHeight: 28)
      if let under { Tree(node: under).environment(\.letters, letters.smaller).padding(.bottom, 8) }
    }.padding(.horizontal, 10).contentShape(.rect).background(on ? AnyShapeStyle(.tint.opacity(0.18)) : over ? AnyShapeStyle(Color.wash) : AnyShapeStyle(.clear), in: .rect(cornerRadius: 8, style: .continuous))
      .onHover { over = $0 }.onTapGesture { page.says("click", "sheet \(item.name)") }.accessibilityAddTraits(.isButton).help(item.says)
  }
}
/// What can be done with a list or a page, each as a button. The way out is a press beside it, and needs none.
private struct Keys: View {
  let over: Over
  @Environment(Page.self) private var page
  var body: some View {
    HStack(spacing: 8) {
      if over.list { Text(over.name).font(.system(size: 12)).foregroundStyle(.secondary); Spacer() }
      let main = over.beside && over.keys.count > 1 ? over.keys[0].key : "enter"
      ForEach(over.keys.reversed().filter { ($0.key != "esc" || over.beside) && $0.key != main && !["up", "down", "left", "right"].contains($0.key) }, id: \.self) { one in Button(one.does.prefix(1).uppercased() + one.does.dropFirst()) { page.holds(over.id); page.says("key", one.key); page.waits() }.buttonStyle(.bordered).tint(.primary) }
      if let one = over.keys.first(where: { $0.key == main }) { Button(one.does.prefix(1).uppercased() + one.does.dropFirst()) { page.holds(over.id); page.says("key", one.key); page.waits() }.buttonStyle(.borderedProminent) }
    }.controlSize(.regular).padding(over.list ? 0 : 6).glassEffect(over.list ? .identity : .regular, in: .capsule)
  }
}

/// A press of the right button alone.
struct RightPress: NSViewRepresentable {
  let does: () -> Void
  func makeNSView(context: Context) -> Catches { Catches() }
  func updateNSView(_ view: Catches, context: Context) { view.does = does }
  final class Catches: NSView {
    var does: () -> Void = {}
    override func hitTest(_ at: NSPoint) -> NSView? { if let now = NSApp.currentEvent, now.type == .rightMouseDown || now.type == .leftMouseDown && now.modifierFlags.contains(.control) { super.hitTest(at) } else { nil } }
    override func rightMouseDown(with event: NSEvent) { does() }
    override func mouseDown(with event: NSEvent) { does() }
  }
}
private struct MenuAt: NSViewRepresentable {
  let over: Over?
  @Environment(Page.self) private var page
  func makeCoordinator() -> Hand { Hand() }
  func makeNSView(context: Context) -> NSView { NSView() }
  func updateNSView(_ view: NSView, context: Context) {
    let hand = context.coordinator
    guard let those = over?.those else { hand.shown = false; return }
    if hand.shown { return }
    hand.shown = true; hand.picked = nil
    let menu = NSMenu(); menu.autoenablesItems = false
    for (n, one) in those.enumerated() {
      if !one.1 && n == 0 { menu.addItem(.sectionHeader(title: one.0)); continue }
      let item = NSMenuItem(title: one.0.prefix(1).uppercased() + one.0.dropFirst(), action: #selector(Hand.picks), keyEquivalent: "")
      item.tag = n; item.target = hand; item.isEnabled = one.1; menu.addItem(item)
    }
    #if TRY
    return print("menu", menu.items.map(\.title))
    #endif
    DispatchQueue.main.async {
      menu.popUp(positioning: nil, at: NSEvent.mouseLocation, in: nil)
      DispatchQueue.main.async { if let n = hand.picked { page.says("click", "picks \(n)") } else { page.says("key", "esc") } }
    }
  }
  final class Hand: NSObject {
    var shown = false, picked: Int?
    @objc func picks(_ item: NSMenuItem) { picked = item.tag }
  }
}
