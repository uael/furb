import AppKit
import SwiftUI

struct SessionWindow: View {
  @Environment(Page.self) private var page
  @AppStorage("beside") private var beside = true
  @AppStorage("pane") private var pane = 560.0
  private var list: Over? { page.over.last { $0.list } }
  private var instead: Over? { page.over.last { !$0.list && $0.those == nil && $0.room && !$0.beside && ($0.body != nil || !$0.sections.isEmpty) } }
  private var tells: Bool { page.beside.work != nil || page.beside.used > 0 || page.accounts.contains { !$0.limits.isEmpty } }
  var body: some View {
    NavigationSplitView {
      Side().navigationSplitViewColumnWidth(min: 200, ideal: 262, max: 420)
        .toolbar { ToolbarItem { Button("New session", systemImage: "square.and.pencil") { page.says("click", "orders /new") }.help("New session  ⌘N") } }
    } detail: {
      GeometryReader { room in
        // Where both do not fit beside each other, the talk waits until he closes the other. An inspector would keep its old width for it.
        let alone = room.size.width < 740, wide = min(max(pane, 340), max(room.size.width - 400, 340))
        HStack(spacing: 0) {
          if page.pane == nil || !alone { Group { if let instead { Instead(over: instead) } else { Detail() } }.overlay(alignment: .topTrailing) { if let finds = page.finds { Finds(over: finds).id(finds.id).padding(.horizontal, 20).padding(.top, 10) } } }
          if let one = page.pane {
            if !alone { Edge(wide: $pane, now: wide) }
            Pane(over: one).id(one.id).frame(width: alone ? room.size.width : wide)
          }
        }.modifier(Drops())
      }.navigationTitle(instead?.name ?? (page.head.name.isEmpty ? "New session" : page.head.name)).navigationSubtitle(instead?.head.text ?? page.head.folder)
    }
    .inspector(isPresented: Binding(get: { page.pane == nil && beside && tells }, set: { if page.pane == nil { beside = $0 } })) {
      Aside().inspectorColumnWidth(min: 220, ideal: 260, max: 420)
        .toolbar { ToolbarItem { Button("What stands beside it", systemImage: "sidebar.trailing") { if let pane = page.pane { page.says("leaves", pane.id) } else { beside.toggle() } }.disabled(page.pane == nil && !tells).keyboardShortcut("i", modifiers: [.command, .control]).help("\(beside ? "Hide" : "Show") what stands beside the talk  ⌃⌘I") } }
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
    ContentUnavailableView { Label("This window lost furb", systemImage: "bolt.slash") } description: { Text(why).textSelection(.enabled).lineLimit(8) } actions: { Button("Open it again") { page.again?() }.buttonStyle(.borderedProminent).tint(.filled) }
      .fixedSize(horizontal: false, vertical: true).frame(maxWidth: 440).glassEffect(.regular, in: .rect(cornerRadius: 22))
  }
}

struct Side: View {
  @Environment(Page.self) private var page
  var body: some View {
    TimelineView(.everyMinute) { now in
      List(selection: Binding<String?>(get: { page.head.id }, set: { if let to = $0, to != page.head.id { page.says("click", "near \(to)") } })) {
        ForEach(page.projects) { project in
          Section(isExpanded: Binding(get: { !project.shut }, set: { _ in page.says("click", "project \(project.id)") })) {
            ForEach(project.rows) { place in if let box = page.sessions[place.id] { SessionRow(box: box, id: place.id, deep: place.deep, now: now.date).tag(place.id) } }
          } header: { Text(project.name).help(project.folder) }
        }
      }.listStyle(.sidebar)
        .safeAreaBar(edge: .bottom) { if let press = page.newer.last { HStack { Text(page.newer[0].text.capital).foregroundStyle(.secondary).lineLimit(1); Spacer(); Button(press.text.capital) { page.says("click", press.on) } }.controlSize(.small).pad(14, 10) } }
    }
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
        if !one.more.blank { HStack(spacing: 6) { Facts(pieces: one.more, size: 12) } }
      }
    }.padding(.leading, CGFloat(deep) * 14).padding(.vertical, 2).foregroundStyle(quiet ? .secondary : .primary).help(one.says)
      .overlay { RightPress { page.says("menu", "near \(id)", 0, 0) } }
  }
}
struct Detail: View {
  @Environment(Page.self) private var page
  var body: some View {
    GeometryReader { room in
      ScrollView {
        TalkRows().frame(maxWidth: 760).padding(.horizontal, 28).padding(.top, 18).padding(.bottom, 20).frame(maxWidth: .infinity).background(Ground())
      }.id(page.head.id)
        .defaultScrollAnchor(.bottom, for: .alignment)
        .onChange(of: page.talk.goes) { page.reads.goes($1) }
        .scrollEdgeEffectStyle(.hard, for: .top)
        .overlay(alignment: .bottom) { if let new = page.below { Down(new: new).padding(12) } }
        .safeAreaBar(edge: .bottom) { Foot(high: room.size.height * 0.8).frame(maxWidth: 760).padding(.horizontal, 28).padding(.bottom, 16).frame(maxWidth: .infinity) }
    }
  }
}
private struct Down: View {
  let new: Bool
  @Environment(Page.self) private var page
  var body: some View {
    Button { page.says("key", "ctrl+end") } label: { Label(new ? "New below" : "To the end", systemImage: "arrow.down").pad(12, 7).paper(.capsule) }
      .buttonStyle(.plain).fontWeight(.semibold).foregroundStyle(new ? Color.accent : .secondary)
  }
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
      .onExitCommand { page.says("key", "esc") }
      .safeAreaBar(edge: .bottom) { Keys(over: over) }
  }
}
/// What stands beside the talk, such as what changed or a file.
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
        }.pad(14, 8)
      }
      .safeAreaBar(edge: .bottom) { if !over.writes, !over.keys.isEmpty { Keys(over: over) } }
      .onExitCommand { page.says("leaves", over.id) }
  }
}

private extension View {
  /// A paper over the talk, since glass turns dark over a grey message, also in a light window.
  func paper(_ shape: some InsettableShape = .rect(cornerRadius: 14)) -> some View { background(.background, in: shape).overlay { shape.strokeBorder(Color.line) } }
}
/// Where he writes. A question stands right above his words, since these can be its answer.
struct Foot: View {
  let high: CGFloat
  @Environment(Page.self) private var page
  @Environment(\.letters) private var letters
  private var works: Bool { ["works", "waits"].contains(page.sessions[page.head.id]?.it.how ?? "") }
  var body: some View {
    VStack(alignment: .leading, spacing: 10) {
      ForEach(page.over.filter { !$0.list && $0.those == nil && !$0.room && $0.finds == nil }, id: \.id) { over in if let body = over.body { Tree(node: body.bare).pad(14, 10).paper() } }
      each(page.notices) { Text(letters.text($1, size: letters.words - 1)).textSelection(.enabled).pad(14, 8).paper() }
      if !page.answered.isEmpty { Text(letters.text(page.answered, size: letters.words - 1)).padding(.horizontal, 14) }
      VStack(alignment: .leading, spacing: 0) {
        if let card = page.card {
          let who = HStack(spacing: 7) {
            Stands(how: "asks", unread: false); Text(card.who).fontWeight(.semibold); Text(card.waits).foregroundStyle(.tertiary).monospacedDigit()
          }.lineLimit(1)
          let ways = HStack(spacing: 7) {
            ForEach(card.ways, id: \.self) { way in Button(way.text.capital) { page.says("click", way.on) } }
            if card.from != page.head.id {
              if card.free, !page.draft.text.isEmpty { Button("Answer with your words") { page.says("key", "tab") } }
              Button("Go there") { page.says("click", "near \(card.from)") }
            }
          }.buttonStyle(.bordered).tint(.primary).controlSize(.small)
          if case .words(let tabs)? = card.tabs { ScrollView(.horizontal) { HStack(spacing: 14) { Facts(pieces: tabs[0].pieces, size: 12.5) } }.scrollIndicators(.never).padding(.bottom, 12) }
          ViewThatFits(in: .horizontal) { HStack { who; Spacer(); ways }; VStack(alignment: .leading, spacing: 8) { who; ways } }.font(.system(size: 12)).padding(.bottom, 12)
          ScrollView { Ask(card: card) }.scrollBounceBehavior(.basedOnSize).frame(maxHeight: high, alignment: .top).fixedSize(horizontal: false, vertical: true).padding(.bottom, 14)
        }
        if !page.draft.names.isEmpty { Names(); Divider().padding(.vertical, 10) }
        Field().padding(.bottom, 11)
        bar
      }.padding(.horizontal, 16).padding(.top, 14).padding(.bottom, 11).glassEffect(.regular, in: .rect(cornerRadius: 22))
    }
  }
  private var bar: some View {
    HStack(spacing: 14) {
      Button("Add a file", systemImage: "plus", action: adds).labelStyle(.iconOnly).help("Add a file or a picture")
      if !page.head.model.isEmpty {
        Button { page.says("click", "view model") } label: { Text(page.head.model).contentShape(.rect) }.help("Change the model  ⇧⌘M")
        if !page.head.effort.isEmpty { Button { page.says("key", "f3") } label: { Text(page.head.effort).foregroundStyle(.tertiary).contentShape(.rect) }.padding(.leading, -8).help("How much it thinks  ⇧⌘E") }
      }
      if page.draft.python { Text("Python").font(.system(size: 11, weight: .medium)).pad(7, 2).background(Color.wash, in: .capsule) }
      Spacer()
      ViewThatFits(in: .horizontal) { stands(page.head.stands); stands(Array(page.head.stands.prefix(2))); Color.clear.frame(width: 0, height: 0) }.layoutPriority(-1)
      if let full = page.beside.full { Button { page.says("click", "orders /context") } label: { HStack(spacing: 4) { ProgressView(value: min(full, 1)).progressViewStyle(.circular).controlSize(.mini).tint(.secondary); Text("\(Int((full * 100).rounded()))%").font(.system(size: 11)).monospacedDigit() }.contentShape(.rect) }.help("How full the context of this session is") }
      if let card = page.card, card.submits, page.draft.text.isEmpty { Button("Answer") { page.says("click", card.press) }.buttonStyle(.borderedProminent).tint(.filled).disabled(!card.ready) }
      else if ["answer", "words"].contains(page.draft.does), !page.draft.text.isEmpty { Button("Answer") { page.says("key", "enter") }.buttonStyle(.borderedProminent).tint(.filled) }
      else if works && page.draft.text.isEmpty { Button("Stop", systemImage: "stop.circle.fill") { page.says("click", "orders /stop") }.labelStyle(.iconOnly).font(.system(size: 24)).foregroundStyle(.primary).help("Stop  ⌘.") }
      else { Button("Send", systemImage: "arrow.up.circle.fill") { page.says("key", "enter") }.labelStyle(.iconOnly).font(.system(size: 24)).foregroundStyle(page.draft.text.isEmpty ? Color.primary.opacity(0.2) : .accent).disabled(page.draft.text.isEmpty).help("Send  ↩") }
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
  @Environment(\.letters) private var letters
  var body: some View {
    ScrollViewReader { to in
      ScrollView {
        LazyVStack(spacing: 0) {
          each(page.draft.names) { n, one in
            Button { page.says("click", "take \(one.name)" + (one.what.hasPrefix("session of ") ? " \(one.what)" : "")) } label: {
              HStack(spacing: 10) {
                let shown = one.shown.sides.0
                ForEach(shown.signs, id: \.self) { Sign(piece: $0) }
                Text(letters.text(shown.words, size: 13)).fontWeight(.medium).lineLimit(1).truncationMode(.middle).frame(minWidth: 84, alignment: .leading).layoutPriority(1); Text(one.beside).foregroundStyle(.secondary).lineLimit(1).truncationMode(.head); Spacer(minLength: 0)
              }
                .font(.system(size: 13)).padding(.horizontal, 9).frame(height: 26).contentShape(.rect).background(n == page.draft.lit ? Color.accent.opacity(0.18) : .clear, in: .rect(cornerRadius: 7))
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
          if !over.counts.isEmpty { Text(over.counts.trimmed.text).font(.system(size: 12)).foregroundStyle(.secondary).monospacedDigit() }
        }.textFieldStyle(.plain).font(.system(size: 17)).padding(.horizontal, 16).frame(height: 50)
          .onSubmit { page.says("key", "enter") }.onExitCommand { page.says("key", "esc") }
          .onKeyPress(.upArrow) { page.says("key", "up"); return .handled }.onKeyPress(.downArrow) { page.says("key", "down"); return .handled }.onKeyPress(.tab) { page.says("key", "tab"); return .handled }
        Divider()
        if let those = over.field?.those, !those.isEmpty { choices(those) }
        // It keeps its height while he seeks, so what stands below the rows stays under his hand.
        Group { if all.isEmpty { Text(over.empty.capital).foregroundStyle(.secondary).multilineTextAlignment(.center).padding(24).frame(maxWidth: .infinity) } else { rows(all) } }
          .frame(minHeight: tall, alignment: .top).onGeometryChange(for: CGFloat.self) { $0.size.height } action: { tall = max(tall, $0) }
        Keys(over: over).pad(14, 9)
      }.frame(width: 620).paper(.rect(cornerRadius: 20)).shadow(color: .black.opacity(0.25), radius: 30, y: 12).padding(.top, 70)
    }.onAppear { sought = over.field?.text ?? over.sought }.onChange(of: writes) { if $1 { page.lets() } }
      .task { while !Task.isCancelled, !writes { writes = true; try? await Task.sleep(for: .milliseconds(50)) } }  // a side that comes in undoes the first
      .onChange(of: sought) { if $1 != (over.field?.text ?? over.sought) { page.says(over.field == nil ? "seeks" : "fills", $1) } }
      .onChange(of: over.field?.says) { sought = over.field?.text ?? over.sought }
      .onDisappear { page.takesKeys?() }
  }
  private func choices(_ those: [String]) -> some View {
    HStack { each(those) { n, one in Button(one) { page.says("click", "field \(n)") }.buttonStyle(.bordered).tint(n == over.field?.pick ? .accent : nil) }; Spacer() }.pad(16, 10)
  }
  private func rows(_ all: [Item]) -> some View {
    ScrollViewReader { to in
      // Few stand as high as they are. Many are drawn only where he sees them.
      ScrollView { Group { if all.count <= 12 { VStack(alignment: .leading, spacing: 0) { those(all) } } else { LazyVStack(alignment: .leading, spacing: 0) { those(all) } } }.padding(.bottom, 6) }.scrollBounceBehavior(.basedOnSize).frame(maxHeight: 420).fixedSize(horizontal: false, vertical: all.count <= 12)
        .padding(.horizontal, 8).onChange(of: over.at) { to.scrollTo($1) }
    }
  }
  private func those(_ all: [Item]) -> some View {
          ForEach(Array(all.enumerated()), id: \.element.id) { n, one in
            if one.name.isEmpty { Text(one.left.trimmed.text).font(.system(size: 11, weight: .semibold)).foregroundStyle(.secondary).padding(.horizontal, 10).padding(.top, n == 0 ? 6 : 14).padding(.bottom, 4) } else { ItemRow(item: one, on: one.name == over.at, under: one.name == over.at ? over.under : nil) }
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
        ForEach(left.signs, id: \.self) { Sign(piece: $0) }
        VStack(alignment: .leading, spacing: 1) {
          Text(letters.text(left.words.close, size: 13)).lineLimit(1)
          if !item.about.isEmpty { Text(item.about).font(.system(size: 11)).foregroundStyle(.secondary).lineLimit(item.about.contains("\n") ? nil : 1) }
        }
        Spacer(minLength: 8)
        HStack(spacing: 10) { Facts(pieces: right.trimmed, size: 13, ink: .dim) }
        if let yes = item.on { Toggle(item.name, isOn: Binding(get: { yes }, set: { _ in page.says("click", "sheet \(item.name)") })).toggleStyle(.switch).controlSize(.mini).labelsHidden() }
        if !item.picks.isEmpty { Picker(item.name, selection: Binding(get: { item.picked }, set: { to in page.says("click", item.picks.first { $0.text == to }?.on ?? "") })) { ForEach(item.picks, id: \.text) { Text($0.text.capital).tag($0.text) } }.labelsHidden().fixedSize() }
        ForEach(item.ways, id: \.self) { way in Button(way.text) { page.says("click", way.on) } }
      }.frame(minHeight: 28).padding(.vertical, item.about.isEmpty ? 0 : 4)
      if let under { Tree(node: under).environment(\.letters, letters.smaller).padding(.bottom, 8) }
    }.padding(.horizontal, 10).contentShape(.rect).background(on ? Color.accent.opacity(0.18) : over ? .wash : .clear, in: .rect(cornerRadius: 8))
      .onHover { over = $0 }.onTapGesture { page.says("click", "sheet \(item.name)") }.accessibilityAddTraits(.isButton).help(item.says)
  }
}
/// What can be done with a list or a page, each as a button, but for the way out, a press beside it.
private struct Keys: View {
  let over: Over
  @Environment(Page.self) private var page
  var body: some View {
    let main = over.beside && over.keys.count > 1 ? over.keys[0].key : "enter"
    HStack(spacing: 8) {
      if over.list { Text(over.name).font(.system(size: 12)).foregroundStyle(.secondary); Spacer() }
      let those = ForEach(over.keys.reversed().filter { ($0.key != "esc" || over.beside) && $0.key != main && !$0.key.contains(/^(up|down|left|right)/) }, id: \.self) { press($0) }
      ViewThatFits(in: .horizontal) { HStack(spacing: 8) { those }.fixedSize(); Menu("More") { those }.fixedSize() }.buttonStyle(.bordered).tint(.primary)
      if let one = over.keys.first(where: { $0.key == main }) { press(one).buttonStyle(.borderedProminent).tint(.filled) }
    }.padding(over.list ? 0 : 6).glassEffect(over.list ? .identity : .regular, in: .capsule).padding(over.list ? 0 : 12).frame(maxWidth: .infinity, alignment: .trailing)
  }
  private func press(_ one: Over.Key) -> some View { Button(one.does.capital) { page.holds(over.id); page.says("key", one.key); page.waits() } }
}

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
      if !one.can && n == 0 { menu.addItem(.sectionHeader(title: one.says)); continue }
      let item = NSMenuItem(title: one.says.capital, action: #selector(Hand.picks), keyEquivalent: "")
      item.tag = n; item.target = hand; item.isEnabled = one.can; menu.addItem(item)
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
