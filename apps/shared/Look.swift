import SwiftUI
#if os(macOS)
import AppKit
typealias Ink = NSColor
typealias Face = NSFont
typealias Outline = NSBezierPath
nonisolated let phone = false
#else
import UIKit
typealias Ink = UIColor
typealias Face = UIFont
typealias Outline = UIBezierPath
nonisolated let phone = true
#endif

extension Ink {
  convenience init(_ rgb: UInt32) { self.init(red: CGFloat(rgb >> 16 & 255) / 255, green: CGFloat(rgb >> 8 & 255) / 255, blue: CGFloat(rgb & 255) / 255, alpha: 1) }
  nonisolated static func each(_ light: UInt32, _ dark: UInt32, _ deep: CGFloat = 1) -> Ink {
    #if os(macOS)
    Ink(name: nil) { Ink($0.bestMatch(from: [.aqua, .darkAqua]) == .darkAqua ? dark : light).withAlphaComponent(deep) }
    #else
    Ink { Ink($0.userInterfaceStyle == .dark ? dark : light).withAlphaComponent(deep) }
    #endif
  }
  #if os(macOS)
  nonisolated static let words = Ink.labelColor, dim = Ink.secondaryLabelColor
  #else
  nonisolated static let words = Ink.label, dim = Ink.secondaryLabel
  #endif
  static let faint = Ink(0x8E8E93)
  nonisolated static let chip = each(0, 0xFFFFFF, 0.06)
  static let accent = each(0x6D3FDC, 0xA78BFA), filled = each(0x6D3FDC, 0x7C5CE0), good = each(0x1F8A4C, 0x5CCB86), bad = each(0xC4362F, 0xFF7B72), warn = each(0x9A6500, 0xF2C14E)
}
extension Color {
  /// `filled` lies under white words, for which the accent of a dark page is too light.
  static let accent = Color(Ink.accent), filled = Color(Ink.filled), faint = Color(Ink.faint)
  static let wash = Color.primary.opacity(0.05), line = Color.primary.opacity(0.1)
}
/// The looks that a widget names. In code each has the ink of Xcode, and between words only those that say something.
private let prose: [Substring: Ink] = ["dim": .dim, "faint": .faint, "good": .good, "bad": .bad, "warn": .warn, "accent": .accent]
private let coded: [Substring: Ink] = prose.merging(["keyword": .each(0xA0258F, 0xFF7AB2), "string": .each(0xC41A16, 0xFF8170), "number": .each(0x1C00CF, 0xD9C97C), "call": .each(0x2C6A73, 0x78C2B3), "rose": .each(0x4B21B0, 0xD0A8FF)]) { one, _ in one }

struct Letters: Equatable {
  var words: CGFloat = phone ? 17 : 14, code: CGFloat = phone ? 13.5 : 12.5
  /// Some 100 letters, as wide for code and tables, so all end at one edge.
  var line: CGFloat { words * 48 }
  var seeks = "", hit: Int?
  var smaller: Letters { var one = self; one.words -= 1; one.code -= 0.5; return one }
  func past(_ n: () -> Int) -> Letters { guard let hit else { return self }; var one = self; one.hit = hit - n(); return one }
  func past(_ nodes: ArraySlice<Node>) -> Letters { past { nodes.reduce(0) { $0 + $1.count(seeks) } } }
  /// Marks what he seeks, most of all where he looks, and gives how many stood there.
  @discardableResult func marks(_ row: NSMutableAttributedString, _ before: Int = 0) -> Int {
    guard !seeks.isEmpty else { return 0 }
    var n = 0, room = NSRange(location: 0, length: row.length)
    while case let at = (row.string as NSString).range(of: seeks, options: .caseInsensitive, range: room), at.location != NSNotFound {
      if hit == before + n { row.addAttributes([.backgroundColor: Ink.systemOrange, .foregroundColor: Ink.black, .hit: true], range: at) } else { row.addAttribute(.backgroundColor, value: Ink.systemYellow.withAlphaComponent(0.4), range: at) }
      n += 1; room = NSRange(location: NSMaxRange(at), length: row.length - NSMaxRange(at))
    }
    return n
  }
  var high: CGFloat { (code * 1.5).rounded() }

  /// With a size it is for `Text`, which draws no round ground.
  func said(_ pieces: [Piece], size: CGFloat? = nil, bold: Bool = false, code: Bool = false, ink: Ink = .words) -> NSMutableAttributedString {
    pieces.reduce(into: NSMutableAttributedString()) { all, one in
      let looks = one.looks, mono = code || looks.contains("code") || looks.contains("mono"), chip = mono && !code && size == nil
      let size = code ? self.code : (size ?? words) * (looks.contains("large") ? looks.contains("less") ? 1.2 : 1.4 : 1) * (mono ? 0.93 : 1)
      let weight: Face.Weight = bold || looks.contains("bold") || looks.contains("large") ? .semibold : .regular
      var face = mono ? Face.monospacedSystemFont(ofSize: size, weight: weight) : Face.systemFont(ofSize: size, weight: weight)
      if looks.contains("italic") {
        #if os(macOS)
        face = Face(descriptor: face.fontDescriptor.withSymbolicTraits(.italic), size: size) ?? face
        #else
        face = face.fontDescriptor.withSymbolicTraits(.traitItalic).map { Face(descriptor: $0, size: size) } ?? face
        #endif
      }
      var how: [NSAttributedString.Key: Any] = [.font: face, .foregroundColor: looks.compactMap { (code ? coded : prose)[$0] }.first ?? ink]
      func airs() { if chip, all.length > 0 { all.addAttribute(.kern, value: 3, range: NSRange(location: all.length - 1, length: 1)) } }
      if chip { how[.backgroundColor] = Ink.chip; airs() }
      if looks.contains("strike") { how[.strikethroughStyle] = NSUnderlineStyle.single.rawValue }
      for (look, ink, deep) in [("found", Ink.systemYellow, 0.45), ("plusword", .good, 0.25), ("minusword", .bad, 0.25)] as [(Substring, Ink, CGFloat)] where looks.contains(look) { how[.backgroundColor] = ink.withAlphaComponent(deep) }
      if let icon = one.icon {
        let sign = NSTextAttachment(), ink = how[.foregroundColor] as! Ink
        #if os(macOS)
        sign.image = Image.sign(icon)?.withSymbolConfiguration(.init(pointSize: size, weight: .regular).applying(.init(paletteColors: [ink])))
        #else
        sign.image = Image.sign(icon)?.applyingSymbolConfiguration(.init(pointSize: size))?.withTintColor(ink, renderingMode: .alwaysOriginal)
        #endif
        if let room = sign.image?.size { sign.bounds = CGRect(origin: CGPoint(x: 0, y: (face.capHeight - room.height) / 2), size: room) }
        return all.append(NSAttributedString(attachment: sign))
      }
      if !one.on.isEmpty, !one.on.hasPrefix("tell "), let to = URL.press(one.on) { how[.link] = to; if looks.contains("link") { how[.foregroundColor] = Ink.accent } }
      all.append(NSAttributedString(string: one.text, attributes: how)); airs()
    }
  }
  func text(_ all: [Piece], size: CGFloat? = nil, bold: Bool = false, code: Bool = false, ink: Ink = .words, seeks: Bool = false) -> AttributedString {
    let row = said(all, size: size ?? words, bold: bold, code: code, ink: ink); if seeks { marks(row) }; return AttributedString(row)
  }

  func page(_ lines: [Line]) -> NSAttributedString {
    let all = NSMutableAttributedString()
    var found = 0
    for (n, line) in lines.enumerated() {
      let how = NSMutableParagraphStyle(), lead = line.how.lead.trimmed, last = n == lines.count - 1
      how.lineSpacing = (words * 0.3).rounded()
      if n > 0, line.heads { how.paragraphSpacingBefore = words }
      let item = !lead.isEmpty, next = last ? [] : lines[n + 1].how.lead
      // One list goes on, and another one begins below it with room between them.
      let more = !next.blank && (next.trimmed.text.first?.isNumber == lead.text.first?.isNumber || next.text.prefix { $0 == " " } != line.how.lead.text.prefix { $0 == " " })
      how.paragraphSpacing = last ? 0 : (words * (item && more ? 0.45 : 0.85)).rounded()
      var row = said(line.pieces.trimmed)
      if line.how.fill == "mark" { row.addAttribute(.backgroundColor, value: Ink.accent.withAlphaComponent(0.2), range: NSRange(location: 0, length: row.length)) }
      found += marks(row, found)
      if item {
        // Two signs of a terminal are one step of a list.
        let begins = CGFloat(((line.how.lead.first { !$0.text.isEmpty }?.text.prefix { $0 == " " }.count ?? 0) + line.how.left) / 2) * words * 1.4, point = lead.text.first == "•", sign = said(lead.map { Piece($0.text, $0.icon == nil ? "" : $0.look) }, bold: point, ink: .words)
        let ends = begins + max(words * 1.4, sign.size().width + words * 0.5)
        how.firstLineHeadIndent = begins + (point ? words * 0.4 : 0); how.headIndent = ends; how.tabStops = [NSTextTab(textAlignment: .left, location: ends)]
        if point { sign.addAttribute(.strokeWidth, value: -10, range: NSRange(location: 0, length: 1)) }  // a larger letter moves its row
        sign.append(NSAttributedString(string: "\t")); sign.append(row); row = sign
      }
      if !last { row.append(NSAttributedString(string: "\n")) }
      row.addAttribute(.paragraphStyle, value: how, range: NSRange(location: 0, length: row.length))
      all.append(row)
    }
    return all
  }
  func lines(_ lines: [[Piece]]) -> NSAttributedString {
    let all = NSMutableAttributedString()
    var found = 0
    for (n, line) in lines.enumerated() {
      let row = said(line, code: true), how = NSMutableParagraphStyle()
      found += marks(row, found)
      if n < lines.count - 1 { row.append(NSAttributedString(string: "\n", attributes: [.font: Face.monospacedSystemFont(ofSize: code, weight: .regular)])) }
      how.minimumLineHeight = high; how.maximumLineHeight = high
      how.headIndent = CGFloat(min(row.string.prefix { $0 == " " }.count, 12) + 2) * code * 0.618  // where it breaks, further in
      row.addAttributes([.paragraphStyle: how, .baselineOffset: (high - code * 1.2) / 2], range: NSRange(location: 0, length: row.length))
      all.append(row)
    }
    return all
  }
}
extension NSAttributedString.Key { static let hit = Self("hit") }
extension Color { init(look: String) { self.init(look.split(separator: " ").compactMap { coded[$0] }.first ?? .dim) } }
extension EnvironmentValues { @Entry var letters = Letters(); @Entry var plated = false }
extension URL {
  static func press(_ name: String) -> URL? { var one = URLComponents(); one.scheme = "furb"; one.path = name; return one.url }
  var press: String? { scheme == "furb" ? URLComponents(url: self, resolvingAgainstBaseURL: false)?.path : nil }
}

extension Image {
  #if os(macOS)
  static func of(_ bytes: Data) -> Image? { NSImage(data: bytes).map { Image(nsImage: $0) } }
  static func sign(_ name: String) -> NSImage? { NSImage(systemSymbolName: signs[name] ?? "circle.dotted", accessibilityDescription: name) }
  #else
  static func of(_ bytes: Data) -> Image? { UIImage(data: bytes).map { Image(uiImage: $0) } }
  static func sign(_ name: String) -> UIImage? { UIImage(systemName: signs[name] ?? "circle.dotted") }
  #endif
}
let signs = ["folded": "chevron.right", "open": "chevron.down", "failed": "xmark.circle", "stopped": "stop.circle", "stuck": "exclamationmark.triangle.fill", "done": "checkmark.circle", "asks": "questionmark.circle.fill", "paused": "pause.circle",
  "unread": "circle.fill", "pinned": "pin.fill", "new": "sparkle", "notice": "exclamationmark.circle", "ticked": "checkmark.square.fill", "unticked": "square", "todo": "square", "picked": "largecircle.fill.circle", "unpicked": "circle", "rises": "arrow.up", "falls": "arrow.down",
  "back": "chevron.left", "next": "chevron.right", "more": "chevron.down", "came": "arrow.turn.down.right", "gave": "arrow.right", "swaps": "arrow.left.arrow.right", "drop": "xmark", "close": "xmark", "stop": "stop.fill", "swatch": "square.fill", "file": "doc", "folder": "folder", "agent": "cpu", "person": "person", "star": "star"]
struct Sign: View {
  let piece: Piece
  var body: some View {
    if let icon = piece.icon { Image(systemName: signs[icon] ?? "circle.dotted").foregroundStyle(icon == "unread" ? .blue : icon == "swatch" ? Color(look: String(piece.look.prefix { $0 != " " })) : Color(piece.looks.compactMap { prose[$0] }.first ?? .dim)) }
  }
}
