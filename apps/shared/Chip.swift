import SwiftUI

/// A file, a picture or a long paste in his words, as one sign with its name.
nonisolated final class Chip: NSTextAttachment {
  let sign: Unicode.Scalar, name: String
  init(_ sign: Unicode.Scalar, _ thing: Piece, _ size: CGFloat) {
    let icon = ["picture": "photo", "paste": "doc.on.clipboard", "file": "doc", "skill": "sparkles", "agent": "cpu"][thing.look] ?? "paperclip"
    self.sign = sign; let words = String(thing.text.drop { !$0.isLetter && !$0.isNumber && !"@$._/~".contains($0) }); name = thing.look == "file" ? URL(fileURLWithPath: words).lastPathComponent : words
    super.init(data: nil, ofType: nil)
    let drawn = NSAttributedString(string: name, attributes: [.font: Face.systemFont(ofSize: size - 1.5, weight: .medium), .foregroundColor: Ink.words])
    let room = CGSize(width: ceil(drawn.size().width) + size + 26, height: ceil(size * 1.5)), plate = CGRect(origin: .zero, size: room).insetBy(dx: 2, dy: 1)
    func draws(_ mark: CGSize, _ sets: (CGRect) -> Void) {
      sets(CGRect(x: plate.minX + 7, y: plate.midY - mark.height / 2, width: mark.width, height: mark.height))
      drawn.draw(at: CGPoint(x: plate.minX + size + 12, y: plate.midY - drawn.size().height / 2))
    }
    #if os(macOS)
    image = NSImage(size: room, flipped: false) { _ in
      Ink.words.withAlphaComponent(0.09).setFill(); NSBezierPath(roundedRect: plate, xRadius: 6, yRadius: 6).fill()
      if let mark = NSImage(systemSymbolName: icon, accessibilityDescription: thing.look)?.withSymbolConfiguration(.init(pointSize: size - 3, weight: .regular).applying(.init(paletteColors: [.dim]))) { draws(mark.size) { mark.draw(in: $0) } }
      return true
    }
    #else
    image = UIGraphicsImageRenderer(size: room).image { _ in
      Ink.words.withAlphaComponent(0.09).setFill(); UIBezierPath(roundedRect: plate, cornerRadius: 6).fill()
      if let mark = UIImage(systemName: icon)?.applyingSymbolConfiguration(.init(pointSize: size - 3))?.withTintColor(.dim) { draws(mark.size) { mark.draw(in: $0) } }
    }
    #endif
    bounds = CGRect(x: 0, y: -size * 0.38, width: room.width, height: room.height)
  }
  required init?(coder: NSCoder) { nil }
  /// The words of a draft with each thing as its one sign, and how far its caret stands in them.
  @MainActor static func words(_ draft: Draft, _ size: CGFloat, _ how: [NSAttributedString.Key: Any]) -> (NSAttributedString, Int) {
    let all = NSMutableAttributedString()
    var caret = 0
    for (n, one) in draft.text.unicodeScalars.enumerated() {
      let thing = Int(one.value) - 0xE000
      let part = draft.things.indices.contains(thing) ? NSMutableAttributedString(attachment: Chip(one, draft.things[thing], size)) : NSMutableAttributedString(string: String(one))
      part.addAttributes(how, range: NSRange(location: 0, length: part.length)); all.append(part); if n < draft.at { caret = all.length }
    }
    return (all, caret)
  }
}
extension NSTextStorage {
  /// What each thing in it is called, for who does not see it.
  var names: [String] { var all: [String] = []; enumerateAttribute(.attachment, in: NSRange(location: 0, length: length)) { chip, _, _ in if let chip = chip as? Chip { all.append(chip.name) } }; return all }
  /// What stands there, as furb writes it: each thing as its one sign.
  func signed(_ range: NSRange) -> String {
    var all = ""
    enumerateAttribute(.attachment, in: range) { chip, part, _ in all += (chip as? Chip).map { String($0.sign) } ?? (string as NSString).substring(with: part) }
    return all
  }
}
