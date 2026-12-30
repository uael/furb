import AppKit
import SwiftUI

struct SessionWindow: View {
  @Environment(Page.self) private var page
  @AppStorage("beside") private var beside = true
  @AppStorage("pane") private var pane = 560.0
  /// Where the talk gets narrow, what stands beside it goes. Opened there it lies over it, so nothing else moves.
  @State private var narrow = false
  @State private var peeks = false
  @State private var columns = NavigationSplitViewVisibility.all
  private var opens: Bool { get { narrow ? peeks : beside } nonmutating set { if narrow { peeks = newValue } else { beside = newValue } } }
  var instead: Over? { page.at("room") }
  private var tells: Bool { page.beside.work != nil || page.beside.used > 0 || !page.accounts.isEmpty }
  var body: some View {
    NavigationSplitView(columnVisibility: $columns) {
      Side().navigationSplitViewColumnWidth(min: 200, ideal: 262, max: 420)
        .toolbar { ToolbarItem { Button("New session", systemImage: "square.and.pencil") { page.presses("orders /new") }.help("New session  ⌘N") } }
    } detail: {
      GeometryReader { room in
        // Where both do not fit, the talk waits until he closes the other. An inspector of the system ends the app where it and the list want the same room.
        let all = room.size.width, alone = all < 740, wide = alone ? all : min(max(pane, 340), all - 400), aside = page.pane == nil && opens && tells
        HStack(spacing: 0) {
          if page.pane == nil || !alone { Group { if let instead { Instead(over: instead) } else { Detail() } }.overlay(alignment: .topTrailing) { if let finds = page.finds { Finds(over: finds).padding(.horizontal, 20).padding(.top, 10) } } }
          if let one = page.pane {
            if !alone { Edge(wide: $pane, now: wide) }
            Pane(over: one).id(one.id).frame(width: wide)
          }
        }.padding(.trailing, aside && !narrow ? 260 : 0)
          .overlay(alignment: .trailing) { if aside { HStack(spacing: 0) { Divider().ignoresSafeArea(); Aside() }.frame(width: 260).background(.windowBackground.shadow(.drop(radius: narrow ? 12 : 0))) } }
          .modifier(Drops()).onChange(of: all < 660, initial: true) { narrow = all < 660; peeks = false }
      }.navigationTitle(instead?.name ?? (page.head.name.isEmpty ? "New session" : page.head.name)).navigationSubtitle(instead?.head.text ?? page.head.folder)
    }
    .toolbar {
      ToolbarItemGroup(placement: .navigation) {
        Button("Back", systemImage: "chevron.left") { page.presses("back") }.disabled(!page.head.back && instead == nil).help("Back  ⌘[")
        Button("Forward", systemImage: "chevron.right") { page.presses("ahead") }.disabled(!page.head.ahead).help("Forward  ⌘]")
      }
      ToolbarItem(placement: .primaryAction) { Button("Go to", systemImage: "magnifyingglass") { page.says("key", "ctrl+p") }.help("Go to a session or a command  ⌘K") }
      ToolbarItem(placement: .primaryAction) { Button("What stands beside it", systemImage: "sidebar.trailing") { if let pane = page.pane { page.says("leaves", pane.id) } else { opens.toggle() } }.disabled(page.pane == nil && !tells).keyboardShortcut("i", modifiers: [.command, .control]).help("What stands beside the talk  ⌃⌘I") }
    }
    .frame(minWidth: columns == .detailOnly ? 420 : 660, minHeight: 360)
    .overlay { if let list = page.at("list") { Panel(over: list).id(list.id) } }
    .overlay { if let why = page.ended { lost(why) } }
    .background { MenuAt(over: page.at("menu")) }
  }
  private func lost(_ why: String) -> some View {
    ContentUnavailableView { Label("This window lost furb", systemImage: "bolt.slash") } description: { Text(why).textSelection(.enabled).lineLimit(8) } actions: { Button("Open it again") { page.again?() }.buttonStyle(.borderedProminent).tint(.filled) }
      .fixedSize(horizontal: false, vertical: true).frame(maxWidth: 440).glassEffect(.regular, in: .rect(cornerRadius: 22))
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

struct Side: View {
  @Environment(Page.self) private var page
  var body: some View {
    TimelineView(.everyMinute) { now in
      List(selection: Binding<String?>(get: { page.head.id }, set: { if let to = $0, to != page.head.id { page.presses("near \(to)") } })) {
        Projects(now: now.date) { one in one.tag(one.id).overlay { RightPress { page.says("menu", "near \(one.id)", 0, 0) } } }
      }.listStyle(.sidebar)
        .safeAreaBar(edge: .bottom) { if let press = page.newer.last { HStack { Text(page.newer[0].text.capital).foregroundStyle(.secondary).lineLimit(1); Spacer(); Button(press.text.capital) { page.presses(press.on) } }.controlSize(.small).pad(14, 10) } }
    }
  }
}
struct Detail: View {
  @Environment(Page.self) private var page
  @Environment(\.letters) private var letters
  var body: some View {
    GeometryReader { room in
      ScrollView {
        TalkRows().mid(letters.line).padding(.top, 18).padding(.bottom, 20).background(Ground())
      }.id(page.head.id)
        .defaultScrollAnchor(.bottom, for: .alignment)
        .onChange(of: page.talk.goes) { page.reads.goes($1) }
        .scrollEdgeEffectStyle(.hard, for: .top)
        .overlay(alignment: .bottom) {
          if let new = page.below {
            let left = Int(page.left / letters.high)
            Button { page.says("key", "ctrl+end") } label: { HStack(spacing: 10) { Label(new ? "New below" : left > 1 ? "\(left) more lines" : "To the end", systemImage: "arrow.down").fixedSize(); if !page.talk.asks.isEmpty { Text(page.talk.asks).foregroundStyle(.primary).lineLimit(1) } }.pad(12, 7).paper(.capsule) }
              .buttonStyle(.plain).fontWeight(.semibold).foregroundStyle(new ? Color.accent : .secondary).padding(12)
          }
        }
        .overlay(alignment: .top) {
          if let asked = page.above, page.finds == nil {
            Button { page.presses("asked_above \(asked[0])") } label: { HStack(spacing: 10) { Text(asked[1]).lineLimit(1); Spacer(); Text(asked[2]).monospacedDigit() }.aside(13).mid(letters.line).frame(height: 32).background(.background).overlay(alignment: .bottom) { Divider() }.contentShape(.rect) }
              .buttonStyle(.plain).help("Go to this message")
          }
        }
        .safeAreaBar(edge: .bottom) { Foot(high: max(room.size.height * 0.8 - 150, 120)).mid(letters.line).padding(.bottom, 16) }
    }
  }
}
private struct Finds: View {
  let over: Over
  private var finds: [String] { over.finds ?? ["", ""] }
  @Environment(Page.self) private var page
  @State private var sought = ""
  @State private var fresh = true
  @FocusState private var writes: Bool
  var body: some View {
    HStack(spacing: 10) {
      Image(systemName: "magnifyingglass").foregroundStyle(.secondary)
      TextField("Find in this session", text: $sought).textFieldStyle(.plain).focused($writes).frame(width: 200)
        .onKeyPress(keys: [.return]) { page.seeks(older: !$0.modifiers.contains(.shift)); return .handled }
        .onExitCommand { ends() }
      if !finds[1].isEmpty { Text(finds[1]).aside().monospacedDigit().lineLimit(1) }
      Button("Older", systemImage: "chevron.up") { page.seeks(older: true) }.help("Older  ↩"); Button("Newer", systemImage: "chevron.down") { page.seeks(older: false) }.help("Newer  ⇧↩")
      Button("Done", systemImage: "xmark") { ends() }.help("Done  esc")
    }.labelStyle(.iconOnly).buttonStyle(.borderless).padding(.horizontal, 14).frame(height: 38).glassEffect(.regular, in: .capsule)
      .onAppear { sought = finds[0]; writes = true; page.waits() }
      .onChange(of: sought) { if $1 != finds[0] { fresh = false; page.says("seeks", $1) } }
      .onChange(of: writes) { if $1 { page.holds(over.id); page.takesFind = { writes = true }; page.lets() } }
      .onReceive(NotificationCenter.default.publisher(for: NSTextView.didChangeSelectionNotification)) {  // the system chooses all
        if fresh, let words = $0.object as? NSTextView, words.selectedRange().length > 0 { fresh = false; words.moveToEndOfDocument(nil) }
      }
      .onDisappear { page.takesFind = nil; page.takesKeys?() }
  }
  private func ends() { page.strikes("esc", in: over.id) }
}
struct Instead: View {
  let over: Over
  @Environment(\.letters) private var letters
  @Environment(Page.self) private var page
  var body: some View {
    Group { if let body = over.body { ScrollView { Tree(node: body).mid(letters.line).padding(.vertical, 28) } } else { Sections(over: over).contentMargins(.vertical, 20, for: .scrollContent).frame(maxWidth: 800) } }.frame(maxWidth: .infinity).scrollEdgeEffectStyle(.hard, for: .top)
      .onExitCommand { page.says("key", "esc") }
      .safeAreaBar(edge: .bottom) { Keys(over: over) }
  }
}
struct Pane: View {
  let over: Over
  @Environment(Page.self) private var page
  @Environment(\.letters) private var letters
  var body: some View {
    Sections(over: over).scrollEdgeEffectStyle(.hard, for: .top)
      .safeAreaBar(edge: .top) {
        HStack(spacing: 10) {
          VStack(alignment: .leading, spacing: 1) { Text(over.name).fontWeight(.semibold); if !over.head.blank { Text(letters.text(over.head, size: letters.words - 2, ink: .dim)).lineLimit(1).truncationMode(.middle) } }
          Spacer(); Button("Close", systemImage: "xmark") { page.says("leaves", over.id) }.labelStyle(.iconOnly).buttonStyle(.borderless).foregroundStyle(.secondary).help("Close  esc")
        }.pad(14, 8)
      }
      .safeAreaBar(edge: .bottom) { if !over.writes, !over.keys.isEmpty { Keys(over: over) } }
      .onExitCommand { page.says("leaves", over.id) }
  }
}

private extension View {
  /// Glass turns dark over a grey message, also in a light window.
  func mid(_ most: CGFloat) -> some View { frame(maxWidth: most).padding(.horizontal, 28).frame(maxWidth: .infinity) }
  func paper(_ shape: some InsettableShape = .rect(cornerRadius: 14)) -> some View { background(.background, in: shape).overlay { shape.strokeBorder(Color.line) } }
  func aside(_ size: CGFloat = 12) -> some View { font(.system(size: size)).foregroundStyle(.secondary) }
}
/// A question stands above his words, since these can be its answer.
struct Foot: View {
  let high: CGFloat
  @Environment(Page.self) private var page
  @Environment(\.letters) private var letters
  var body: some View {
    let all = page.frame["page"] ?? [], box = all.filter(["card", "input", "bar"].contains)
    VStack(alignment: .leading, spacing: 10) {
      ForEach(all.filter { !box.contains($0) }, id: \.self) { part($0) }
      VStack(alignment: .leading, spacing: 0) { ForEach(box, id: \.self) { if $0 == "bar" { bar } else { part($0) } } }.padding(.horizontal, 16).padding(.top, 14).padding(.bottom, 11).glassEffect(.regular, in: .rect(cornerRadius: 22))
    }
  }
  @ViewBuilder private func part(_ name: String, short: Bool = false) -> some View {
    switch name {
    case "views": ForEach(page.over.filter { $0.place == "above" }, id: \.id) { over in if let body = over.body { Tree(node: body.bare).pad(14, 10).paper() } }
    case "notices":
      each(page.notices) { Text(letters.text($1, size: letters.words - 1)).textSelection(.enabled).pad(14, 8).paper() }
      if !page.answered.isEmpty { Text(letters.text(page.answered, size: letters.words - 1)).padding(.horizontal, 14) }
    case "card": if let card = page.card {
      let who = HStack(spacing: 7) {
        Stands(how: "asks", unread: false); Text(card.who).fontWeight(.semibold); Text(card.waits).foregroundStyle(.tertiary).monospacedDigit()
      }.lineLimit(1)
      let ways = HStack(spacing: 7) {
        ForEach(card.ways, id: \.self) { way in Button(way.text.capital) { page.presses(way.on) } }
      }.buttonStyle(.bordered).tint(.primary).controlSize(.small)
      if case .words(let tabs)? = card.tabs { ScrollView(.horizontal) { HStack(spacing: 14) { Facts(pieces: tabs[0].pieces, size: 12.5) } }.scrollIndicators(.never).padding(.bottom, 12) }
      ViewThatFits(in: .horizontal) { HStack { who; Spacer(); ways }; VStack(alignment: .leading, spacing: 8) { who; ways } }.font(.system(size: 12)).padding(.bottom, 12)
      Ask(card: card, high: high).padding(.bottom, 14)
    }
    case "input":
      if !page.draft.names.isEmpty { names; Divider().padding(.vertical, 10) }
      Field().padding(.bottom, 11)
    case "model": if !page.head.model.isEmpty { Button { page.presses("view model") } label: { Text(page.head.model).contentShape(.rect) }.help("Change the model  ⇧⌘M") }
    case "effort": if !page.head.effort.isEmpty { Button { page.says("key", "f3") } label: { Text(page.head.effort).foregroundStyle(.tertiary).contentShape(.rect) }.padding(.leading, -8).help("How much it thinks  ⇧⌘E") }
    case "python": if page.draft.python { Text("Python").font(.system(size: 11, weight: .medium)).pad(7, 2).background(Color.wash, in: .capsule) }
    case "stands": HStack(spacing: 10) { Facts(pieces: short ? Array(page.head.stands.prefix(2)) : page.head.stands, size: 12.5) }.fixedSize()
    case "used": if let full = page.beside.full { Button { page.presses("orders /context") } label: { HStack(spacing: 4) { ProgressView(value: min(full, 1)).progressViewStyle(.circular).controlSize(.mini).tint(.secondary); Text("\(Int((full * 100).rounded()))%").font(.system(size: 11)).monospacedDigit() }.contentShape(.rect) }.help("How full the context of this session is") }
    case "": Spacer()
    default: EmptyView()
    }
  }
  /// The first row that has room: with less of how it stands, then without what `goes` names, one by one.
  private var bar: some View {
    let empty = page.draft.text.isEmpty, card = page.card.flatMap { $0.submits && empty ? $0 : nil }
    let all = page.frame["bar"] ?? [], goes = (page.frame["goes"] ?? []).filter(all.contains)
    return ViewThatFits(in: .horizontal) {
      ForEach(0..<goes.count * 2 + 2, id: \.self) { n in
        HStack(spacing: 14) {
          Button("Add a file", systemImage: "plus", action: adds).labelStyle(.iconOnly).help("Add a file or a picture")
          ForEach(all.filter { !goes.prefix(n / 2).contains($0) }, id: \.self) { part($0, short: n % 2 == 1) }
          if card != nil || !empty && ["answer", "words"].contains(page.draft.does) {
            Button("Answer") { if let card { page.presses(card.press) } else { page.says("key", "enter") } }.buttonStyle(.borderedProminent).tint(.filled).disabled(card?.ready == false)
          } else {
            Group {
              if empty, ["works", "waits"].contains(page.sessions[page.head.id]?.it.how) { Button("Stop", systemImage: "stop.circle.fill") { page.presses("orders /stop") }.foregroundStyle(.primary).help("Stop  ⌘.") }
              else { Button("Send", systemImage: "arrow.up.circle.fill") { page.says("key", "enter") }.foregroundStyle(empty ? Color.primary.opacity(0.2) : .accent).disabled(empty).help("Send  ↩") }
            }.labelStyle(.iconOnly).font(.system(size: 24))
          }
        }
      }
    }.buttonStyle(.plain).foregroundStyle(.secondary).font(.system(size: 12.5))
  }
  private func adds() {
    let asks = NSOpenPanel(); asks.allowsMultipleSelection = true; asks.canChooseDirectories = true
    if asks.runModal() == .OK { page.brings(asks.urls.map(\.path)) }
  }
  private var names: some View {
    ScrollViewReader { to in
      ScrollView {
        LazyVStack(spacing: 0) {
          each(page.draft.names) { n, one in
            Button { page.presses(one.on) } label: {
              HStack(spacing: 10) {
                ForEach(one.shown.signs, id: \.self) { Sign(piece: $0) }
                Text(letters.text(one.shown.words, size: 13)).fontWeight(.medium).lineLimit(1).truncationMode(.middle).frame(minWidth: 84, alignment: .leading).layoutPriority(1); Text(one.beside).foregroundStyle(.secondary).lineLimit(1).truncationMode(.head); Spacer(minLength: 0)
              }
                .font(.system(size: 13)).padding(.horizontal, 9).frame(height: 26).contentShape(.rect).modifier(Lights(on: n == page.draft.lit))
            }.buttonStyle(.plain).id(n)
          }
        }
      }.frame(height: CGFloat(min(page.draft.names.count, 8)) * 26).onChange(of: page.draft.lit) { to.scrollTo($1) }
    }
  }
}

struct Panel: View {
  let over: Over
  @Environment(Page.self) private var page
  @State private var sought = ""
  @State private var tall: CGFloat = 0
  @FocusState private var writes: Bool
  var body: some View {
    let all = page.lists[over.id] ?? [], asks = over.field, stood = asks?.text ?? over.sought, writes_ = asks?.writes ?? true, alone = asks != nil && all.isEmpty
    ZStack(alignment: .top) {
      Color.black.opacity(0.12).ignoresSafeArea().onTapGesture { page.says("key", "esc") }
      VStack(spacing: 0) {
        if let asks { Text(asks.says).font(.system(size: 14, weight: .semibold)).frame(maxWidth: .infinity, alignment: .leading).padding([.horizontal, .top], 16).padding(.bottom, writes_ ? 0 : 16) }
        if writes_ { HStack(spacing: 10) {
          Image(systemName: over.hint.isEmpty ? "pencil" : "magnifyingglass").foregroundStyle(.secondary)
          Group { if asks?.hidden == true { SecureField("", text: words) } else { TextField(over.hint, text: words) } }.focused($writes)
          if !over.counts.isEmpty { Text(over.counts.trimmed.text).aside().monospacedDigit() }
        }.textFieldStyle(.plain).font(.system(size: 17)).padding(.horizontal, 16).frame(height: 50)
          .onSubmit { page.says("key", "enter") }.onExitCommand { page.says("key", "esc") }
          .onKeyPress(keys: [.upArrow, .downArrow, .tab]) { page.says("key", $0.key == .tab ? "tab" : $0.key == .upArrow ? "up" : "down"); return .handled } }
        Divider()
        if let asks, !asks.those.isEmpty { HStack { each(asks.those) { n, one in Button(one) { page.presses("field \(n)") }.buttonStyle(.bordered).tint(n == asks.pick ? .accent : nil) }; Spacer() }.pad(16, 10) }
        // It stays as high while he seeks.
        Group { if alone { EmptyView() } else if all.isEmpty { Text(over.empty.capital).foregroundStyle(.secondary).multilineTextAlignment(.center).padding(24).frame(maxWidth: .infinity) } else { rows(all) } }
          .frame(minHeight: tall, alignment: .top).onGeometryChange(for: CGFloat.self) { $0.size.height } action: { tall = max(tall, $0) }
        Keys(over: over).pad(14, 9)
      }.frame(maxWidth: alone ? 420 : 620).paper(.rect(cornerRadius: 20)).shadow(color: .black.opacity(0.25), radius: 30, y: 12).padding(.horizontal, 20).padding(.top, 70)
    }.onChange(of: writes) { if $1 { page.lets() } }
      .task(id: writes_) { if !writes_ { page.lets() }; while writes_, !Task.isCancelled, !writes { writes = true; try? await Task.sleep(for: .milliseconds(50)) } }  // a side undoes the first
      .onChange(of: asks?.says, initial: true) { sought = stood }
      .onDisappear { if page.finds == nil { page.takesKeys?() } }
  }
  /// Said at once: an enter struck right behind them comes later.
  private var words: Binding<String> { Binding { sought } set: { if $0 != sought { sought = $0; page.says(over.field == nil ? "seeks" : "fills", $0) } } }
  private func rows(_ all: [Item]) -> some View {
    ScrollViewReader { to in
      // Many are drawn only where he sees them.
      ScrollView { Group { if all.count <= 12 { VStack(alignment: .leading, spacing: 0) { those(all) } } else { LazyVStack(alignment: .leading, spacing: 0) { those(all) } } }.padding(.bottom, 6) }.scrollBounceBehavior(.basedOnSize).frame(maxHeight: 430).fixedSize(horizontal: false, vertical: all.count <= 12)
        .padding(.horizontal, 8).overlay(alignment: .bottom) { Divider() }.onChange(of: over.at) { to.scrollTo($1) }
    }
  }
  private func those(_ all: [Item]) -> some View {
          ForEach(Array(all.enumerated()), id: \.element.id) { n, one in
            if one.name.isEmpty { Text(one.left.text + "  " + one.right.text).font(.system(size: 11, weight: .semibold)).foregroundStyle(.secondary).padding(.horizontal, 10).padding(.top, n == 0 ? 6 : 14).padding(.bottom, 4) } else { ItemRow(item: one, on: one.name == over.at, under: one.name == over.at ? over.under : nil) }
          }
  }
}
private struct ItemRow: View {
  let item: Item, on: Bool, under: Node?
  @Environment(Page.self) private var page
  @Environment(\.letters) private var letters
  var body: some View {
    VStack(alignment: .leading, spacing: 6) {
      HStack(spacing: 8) {
        ForEach(item.left.signs, id: \.self) { Sign(piece: $0) }
        VStack(alignment: .leading, spacing: 1) {
          Text(letters.text(item.left.words.close, size: 13)).lineLimit(1)
          if !item.about.isEmpty { Text(item.about).aside(11).lineLimit(item.about.contains("\n") ? nil : 2) }
        }
        Spacer(minLength: 8)
        HStack(spacing: 10) { Facts(pieces: item.right, size: 13, ink: .dim) }
        Turns(item: item)
      }.frame(minHeight: 28).padding(.vertical, item.about.isEmpty ? 0 : 4)
      if let under { Tree(node: under).environment(\.letters, letters.smaller).padding(.bottom, 8) }
    }.padding(.horizontal, 10).contentShape(.rect).modifier(Lights(on: on))
      .onTapGesture { page.presses("sheet \(item.name)") }.accessibilityAddTraits(.isButton).help(item.says)
  }
}
private struct Keys: View {
  let over: Over
  @Environment(Page.self) private var page
  var body: some View {
    let main = over.beside && over.keys.count > 1 ? over.keys[0].key : "enter"
    HStack(spacing: 8) {
      if over.list { Text(over.field == nil ? over.name : "").aside(); Spacer() }
      let those = ForEach(over.keys.reversed().filter { $0.key != main }, id: \.self) { press($0) }
      ViewThatFits(in: .horizontal) { HStack(spacing: 8) { those }.fixedSize(); Menu("More") { those }.fixedSize() }.buttonStyle(.bordered).tint(.primary)
      if let one = over.keys.first(where: { $0.key == main }) { press(one).buttonStyle(.borderedProminent).tint(.filled).keyboardShortcut(over.field?.writes == false ? .defaultAction : nil) }
    }.padding(over.list ? 0 : 6).glassEffect(over.list ? .identity : .regular, in: .capsule).padding(over.list ? 0 : 12).frame(maxWidth: .infinity, alignment: .trailing)
  }
  func press(_ one: Over.Key) -> some View { Button(one.does.capital) { page.strikes(one.key, in: over.id); page.waits() } }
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
      DispatchQueue.main.async { if let n = hand.picked { page.presses("picks \(n)") } else { page.says("key", "esc") } }
    }
  }
  final class Hand: NSObject {
    var shown = false, picked: Int?
    @objc func picks(_ item: NSMenuItem) { picked = item.tag }
  }
}
