import SwiftUI

/// The sessions as furb orders them, by project and with those below others, or all that hold what he seeks. What a press on one does is of each system.
struct Projects<Row: View>: View {
  let now: Date
  var sought = ""
  @ViewBuilder let row: (SessionRow) -> Row
  @Environment(Page.self) private var page
  var body: some View {
    ForEach(page.projects) { project in
      let those = project.rows.compactMap { at in page.sessions[at.id].flatMap { sought.isEmpty || "\($0.it.name) \($0.it.says)".localizedStandardContains(sought) ? SessionRow(id: at.id, box: $0, deep: at.deep, now: now) : nil } }
      if !those.isEmpty { Section(isExpanded: Binding(get: { !project.shut || !sought.isEmpty }, set: { _ in page.presses("project \(project.id)") })) { ForEach(those) { row($0) } } header: { Text(project.name).help(project.folder) } }
    }
  }
}
struct SessionRow: View, Identifiable {
  let id: String, box: Box<Session>, deep: Int, now: Date
  var body: some View {
    let one = box.it, quiet = ["paused", "ended"].contains(one.how), asks = one.how == "asks", wide: CGFloat = 18
    VStack(alignment: .leading, spacing: phone ? 3 : 1) {
      HStack(alignment: .firstTextBaseline, spacing: 4) {
        Text(one.name).lineLimit(1).fontWeight(asks || one.unread && !quiet ? .semibold : .regular)
          .overlay(alignment: .leading) { Stands(how: one.how, unread: one.unread).font(.system(size: phone ? 17 : 13)).frame(width: wide).offset(x: -wide - 7) }
        if one.pinned { Image(systemName: "pin.fill").font(.caption2).foregroundStyle(.tertiary) }
        Spacer(minLength: 4)
        if one.at > 0 { Text(ago(one.at, now)).font(.subheadline).monospacedDigit().fixedSize().foregroundStyle(.secondary) }
      }
      if !one.says.isEmpty, one.says != one.how { Text(one.says.replacing("`", with: "")).font(.subheadline).foregroundStyle(.secondary).lineLimit(asks ? phone ? 4 : 2 : 1) }
      if !one.more.blank { HStack(spacing: 6) { Facts(pieces: one.more, size: phone ? 15 : 12) } }
    }.padding(.leading, wide + 7 + CGFloat(deep) * 14).padding(.vertical, 2).foregroundStyle(quiet ? .secondary : .primary).help(one.says)
  }
}
