import SwiftUI

/// Each row has its true height, so no way through the talk rests on a guess. They stand in blocks, so a word that comes measures its own block alone.
struct TalkRows: View {
  @Environment(Page.self) private var page
  @Environment(\.letters) private var letters
  var body: some View {
    VStack(alignment: .leading, spacing: letters.words * 1.1) {
      if page.talk.more { ProgressView().controlSize(.small).frame(maxWidth: .infinity) }
      ForEach(page.talk.blocks) { one in BlockOf(keys: one.keys) }
      if page.talk.rows.isEmpty, !page.head.first.isEmpty { ForEach(Array(page.head.first.enumerated()), id: \.offset) { Tree(node: $1) }.padding(.top, 40) }
    }
  }
}
private struct BlockOf: View {
  let keys: [String]
  @Environment(Page.self) private var page
  @Environment(\.letters) private var letters
  var body: some View {
    VStack(alignment: .leading, spacing: letters.words * 1.1) {
      ForEach(keys, id: \.self) { key in
        if key == page.talk.new, !key.isEmpty { New() }
        if let box = page.rows[key] { RowOf(box: box).environment(\.letters, seeks(key)).id(key) }
      }
    }.scrollTargetLayout()
  }
  private func seeks(_ key: String) -> Letters { var one = letters; one.seeks = page.talk.seeks; one.hit = page.talk.hit == key ? page.talk.nth : nil; return one }
}
private struct RowOf: View {
  let box: Box<Node?>
  var body: some View { if let node = box.it { Tree(node: node) } }
}
private struct New: View {
  var body: some View {
    HStack(spacing: 10) { Rectangle().fill(Color.ember.opacity(0.5)).frame(height: 1); Text("New").font(.caption.weight(.semibold)).foregroundStyle(Color.ember); Rectangle().fill(Color.ember.opacity(0.5)).frame(height: 1) }
  }
}

/// How a session stands, told by its form too and not by its color alone.
struct Stands: View {
  let how: String, unread: Bool
  var body: some View {
    switch how {
    case "asks": Image(systemName: "questionmark.circle.fill").foregroundStyle(.white, Color.ember).accessibilityLabel("asks you")
    case "works", "opens": ProgressView().controlSize(.small).scaleEffect(phone ? 0.9 : 0.75).accessibilityLabel("works")
    case "waits": Image(systemName: "clock").foregroundStyle(.secondary).accessibilityLabel("waits")
    case "halted": Image(systemName: "exclamationmark.triangle.fill").foregroundStyle(.yellow).accessibilityLabel("cannot go on")
    case "paused": Image(systemName: "pause.circle").foregroundStyle(.tertiary).accessibilityLabel("paused")
    default: if unread { Circle().fill(.blue).frame(width: 8, height: 8).accessibilityLabel("ended, not read yet").accessibilityAddTraits(.isImage) } else { Color.clear }
    }
  }
}
struct Full: View {
  let of: Double
  var body: some View {
    ZStack { Circle().stroke(Color.primary.opacity(0.14), lineWidth: 2.5); Circle().trim(from: 0, to: of).stroke(.secondary, style: .init(lineWidth: 2.5, lineCap: .round)).rotationEffect(.degrees(-90)) }.frame(width: 13, height: 13)
  }
}
/// How long ago, in as few letters as a list has room for.
func ago(_ at: Double, _ now: Date) -> String {
  let past = max(0, now.timeIntervalSince1970 - at)
  return past < 60 ? "now" : past < 3600 ? "\(Int(past / 60))m" : past < 86400 ? "\(Int(past / 3600))h" : "\(Int(past / 86400))d"
}

/// A question with its answers, each with what speaks for it and against it.
struct Ask: View {
  let card: Card
  @Environment(Page.self) private var page
  @Environment(\.letters) private var letters
  var body: some View {
    VStack(alignment: .leading, spacing: 14) {
      if let asks = card.asks { Tree(node: asks).environment(\.letters, Letters(words: letters.words + 1.5, code: letters.code)) }
      if !card.final.isEmpty { Label(card.final, systemImage: "exclamationmark.triangle").foregroundStyle(Color(Ink.warn)).font(.system(size: letters.words - 1)) }
      if !card.answers.isEmpty { VStack(spacing: 8) { ForEach(Array(card.answers.enumerated()), id: \.offset) { row($0, $1) } } }
    }
  }
  private func row(_ n: Int, _ answer: Card.Answer) -> some View {
    let on = card.many ? card.marked.contains(n) : card.lit == n, sign = card.many ? (on ? "checkmark.square.fill" : "square") : (on ? "checkmark.circle.fill" : "circle")
    return Button { page.says("click", "answer \(card.key) \(n + 1)") } label: {
      HStack(alignment: .firstTextBaseline, spacing: 10) {
        Image(systemName: sign).foregroundStyle(on ? AnyShapeStyle(.tint) : AnyShapeStyle(.tertiary)).font(.system(size: letters.words + 2))
        VStack(alignment: .leading, spacing: 5) {
          Text(answer.name).fontWeight(.medium).multilineTextAlignment(.leading)
          if !answer.says.blank { Text(letters.text(answer.says, size: letters.words - 1, ink: .dim)).lineLimit(on ? nil : 2).multilineTextAlignment(.leading) }
          if on, let shows = answer.shows { Tree(node: shows) }
        }.font(.system(size: letters.words)).frame(maxWidth: .infinity, alignment: .leading)
      }.padding(12).contentShape(.rect)
    }.buttonStyle(.plain)
      .background(on ? AnyShapeStyle(.tint.opacity(0.1)) : AnyShapeStyle(Color.wash), in: .rect(cornerRadius: 12, style: .continuous))
      .overlay { RoundedRectangle(cornerRadius: 12, style: .continuous).strokeBorder(on ? AnyShapeStyle(.tint) : AnyShapeStyle(.clear), lineWidth: 1.5) }
  }
}
