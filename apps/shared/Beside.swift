import SwiftUI

/// What stands beside the talk: the work as kits tell it, the accounts, and what fills the context.
struct Aside: View {
  @Environment(Page.self) private var page
  @Environment(\.letters) private var letters
  var body: some View {
    ScrollView {
      VStack(alignment: .leading, spacing: 22) {
        if let work = page.beside.work { Tree(node: work) }
        let some = page.accounts.filter { !$0.limits.isEmpty }
        if !some.isEmpty { Button { page.says("click", "orders /usage") } label: { VStack(alignment: .leading, spacing: 10) { Text("Accounts").fontWeight(.semibold); ForEach(some, id: \.self) { Left(account: $0) } }.contentShape(.rect) }.buttonStyle(.plain) }
        if page.beside.used > 0 { context }
      }.environment(\.letters, phone ? letters : Letters(words: 13, code: 11.5)).font(.system(size: phone ? letters.words - 1 : 12)).padding(phone ? 20 : 16).frame(maxWidth: .infinity, alignment: .leading)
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
        HStack(spacing: 8) { Text(one.name).foregroundStyle(.secondary).frame(width: phone ? 76 : 56, alignment: .leading).lineLimit(1); ProgressView(value: min(max(one.used, 0), 1)).controlSize(.small).tint(one.used > 0.9 ? .red : .secondary); Text("\(Int(one.used * 100)) %").foregroundStyle(.secondary).monospacedDigit().frame(width: phone ? 54 : 42, alignment: .trailing) }
          .help(one.until > 0 ? "It opens again \(Date(timeIntervalSince1970: one.until).formatted(date: .abbreviated, time: .shortened))" : "")
      }
    }
  }
}
