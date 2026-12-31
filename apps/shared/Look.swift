import SwiftUI

extension Ink {
  nonisolated convenience init(_ rgb: UInt32) { self.init(red: CGFloat(rgb >> 16 & 255) / 255, green: CGFloat(rgb >> 8 & 255) / 255, blue: CGFloat(rgb & 255) / 255, alpha: 1) }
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
  var step: CGFloat { words + 9 }  // of a list, and of words at a sign
  var smaller: Letters { var one = self; one.words -= 1; one.code -= 0.5; return one }
  var high: CGFloat { (code * 1.5).rounded() }

  /// With a size it is for `Text`, which draws no round ground.
  func said(_ pieces: [Piece], size: CGFloat? = nil, bold: Bool = false, code: Bool = false, ink: Ink = .words) -> NSMutableAttributedString {
    pieces.reduce(into: NSMutableAttributedString()) { all, one in
      let looks = one.looks, mono = code || looks.contains("code") || looks.contains("mono"), chip = mono && !code && size == nil
      let size = code ? self.code : (size ?? words) * (looks.contains("large") ? looks.contains("less") ? 1.2 : 1.4 : 1) * (mono ? 0.93 : 1)
      let weight: Face.Weight = bold || looks.contains("bold") || looks.contains("large") ? .semibold : .regular
      var face = mono ? Face.monospacedSystemFont(ofSize: size, weight: weight) : Face.systemFont(ofSize: size, weight: weight)
      if looks.contains("italic"), let lean = CTFontCreateCopyWithSymbolicTraits(face, 0, nil, .traitItalic, .traitItalic) { face = lean }  // a bold one stays bold
      var how: [NSAttributedString.Key: Any] = [.font: face, .foregroundColor: looks.compactMap { (code ? coded : prose)[$0] }.last ?? ink]
      func airs(_ by: CGFloat = 3) { if chip, all.length > 0 { all.addAttribute(.kern, value: by, range: NSRange(location: all.length - 1, length: 1)) } }
      if chip { how[.backgroundColor] = Ink.chip; airs(all.length > 0 && all.attribute(.font, at: all.length - 1, effectiveRange: nil) as? Face == face ? 0 : 3) }  // what he seeks parts one
      if looks.contains("strike") { how[.strikethroughStyle] = NSUnderlineStyle.single.rawValue }
      for (look, ink, deep) in [("found", Ink.systemYellow, 0.45), ("plusword", .good, 0.25), ("minusword", .bad, 0.25)] as [(Substring, Ink, CGFloat)] where looks.contains(look) { how[.backgroundColor] = ink.withAlphaComponent(deep) }
      if looks.contains("hit") { how.merge([.backgroundColor: Ink.systemOrange, .foregroundColor: Ink.black, .hit: true]) { $1 } }
      if let icon = one.icon {
        let sign = NSTextAttachment()
        sign.image = Image.sign(icon, size, how[.foregroundColor] as! Ink)
        if let room = sign.image?.size { sign.bounds = CGRect(origin: CGPoint(x: 0, y: (face.capHeight - room.height) / 2), size: room) }
        return all.append(NSAttributedString(attachment: sign))
      }
      if !one.on.isEmpty, !one.on.hasPrefix("tell "), let to = URL.press(one.on) { how[.link] = to; if looks.contains("link") { how[.foregroundColor] = Ink.accent } }
      all.append(NSAttributedString(string: one.text, attributes: how)); airs()
    }
  }
  func text(_ all: [Piece], size: CGFloat? = nil, bold: Bool = false, code: Bool = false, ink: Ink = .words) -> AttributedString {
    AttributedString(said(all.words, size: size ?? words, bold: bold, code: code, ink: ink))
  }

  func page(_ lines: [Line]) -> NSAttributedString {
    let all = NSMutableAttributedString()
    for (n, line) in lines.enumerated() {
      let how = NSMutableParagraphStyle(), lead = line.how.lead.trimmed, last = n == lines.count - 1
      how.lineSpacing = (words * 0.3).rounded()
      if n > 0, line.heads { how.paragraphSpacingBefore = words }
      let item = !lead.isEmpty, next = last ? [] : lines[n + 1].how.lead, tight = !last && lines[n + 1].tight
      // One list goes on. Another one begins below it, with room between.
      let more = !next.blank && (next.trimmed.text.first?.isNumber == lead.text.first?.isNumber || next.step != line.how.lead.step)
      how.paragraphSpacing = last || tight && next.blank ? 0 : (words * ((item ? more : tight) ? 0.45 : 0.85)).rounded()
      var row = said(line.pieces.trimmed)
      if line.how.fill == "mark" { row.addAttribute(.backgroundColor, value: Ink.accent.withAlphaComponent(0.2), range: row.whole) }
      // Two signs of a terminal are one step of a list.
      let begins = CGFloat((line.how.lead.step + line.how.left) / 2) * step
      how.firstLineHeadIndent = begins; how.headIndent = begins
      if item {
        let point = lead.text.first == "•", sign = said(lead.map { Piece($0.text, $0.look == "dim" ? "" : $0.look) }, size: lead[0].looks.contains("turns") ? words * 0.95 : nil, bold: point)  // the font of a spinner is taller
        let ends = begins + max(step, sign.size().width + words * 0.5)
        how.firstLineHeadIndent = begins + max(0, (words + 1 - sign.size().width) / 2); how.headIndent = ends; how.tabStops = [NSTextTab(textAlignment: .left, location: ends)]
        if point { sign.addAttribute(.strokeWidth, value: -10, range: NSRange(0..<1)) }  // a larger letter moves its row
        sign.append(NSAttributedString(string: "\t")); sign.append(row); row = sign
      }
      if !last { row.append(NSAttributedString(string: "\n")) }
      row.addAttribute(.paragraphStyle, value: how, range: row.whole)
      all.append(row)
    }
    return all
  }
  func lines(_ lines: [[Piece]]) -> NSAttributedString {
    let all = NSMutableAttributedString()
    for (n, line) in lines.enumerated() {
      let row = said(line, code: true), how = NSMutableParagraphStyle()
      if n < lines.count - 1 { row.append(NSAttributedString(string: "\n", attributes: [.font: Face.monospacedSystemFont(ofSize: code, weight: .regular)])) }
      how.minimumLineHeight = high; how.maximumLineHeight = high
      how.headIndent = CGFloat(min(row.string.prefix { $0 == " " }.count, 12) + 2) * code * 0.618  // where it breaks, further in
      row.addAttributes([.paragraphStyle: how, .baselineOffset: (high - code * 1.2) / 2], range: row.whole)
      all.append(row)
    }
    return all
  }
}
extension NSAttributedString.Key { static let hit = Self("hit") }
extension NSAttributedString { var whole: NSRange { NSRange(0..<length) } }
extension Color { init(look: String) { self.init(look.split(separator: " ").compactMap { coded[$0] }.last ?? .dim) } }
extension EnvironmentValues { @Entry var letters = Letters(); @Entry var plated = false }
extension URL {
  static func press(_ name: String) -> URL? { var one = URLComponents(); one.scheme = "furb"; one.path = name; return one.url }
  var press: String? { scheme == "furb" ? URLComponents(url: self, resolvingAgainstBaseURL: false)?.path : nil }
}

nonisolated let signs = ["folded": "chevron.right", "open": "chevron.down", "failed": "xmark.circle", "stopped": "stop.circle", "stuck": "exclamationmark.triangle.fill", "done": "checkmark.circle", "asks": "questionmark.circle.fill", "paused": "pause.circle", "waits": "clock",
  "unread": "circlebadge.fill", "pinned": "pin.fill", "new": "sparkle", "notice": "exclamationmark.circle", "ticked": "checkmark.square.fill", "unticked": "square", "todo": "square", "picked": "largecircle.fill.circle", "unpicked": "circle", "rises": "arrow.up",
  "back": "chevron.left", "branch": "arrow.triangle.branch", "next": "chevron.right", "more": "chevron.down", "came": "arrow.turn.down.right", "gave": "arrow.right", "drop": "xmark", "close": "xmark", "stop": "stop.fill", "swatch": "circlebadge.fill", "file": "doc", "agent": "cpu", "picture": "photo", "paste": "doc.on.clipboard", "session": "paperclip"]
struct Sign: View {
  let piece: Piece
  var body: some View {
    if let icon = piece.icon { Image(systemName: signs[icon] ?? icon).foregroundStyle(icon == "unread" ? .blue : Color(look: piece.look)).accessibilityLabel(icon).accessibilityHidden(icon == "swatch") }
  }
}
