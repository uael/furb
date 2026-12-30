import SwiftUI

struct Aside: View {
  @Environment(Page.self) private var page
  @Environment(\.letters) private var letters
  var body: some View {
    ScrollView {
      VStack(alignment: .leading, spacing: 22) { each(page.beside.rows) { Tree(node: $1) } }
        .environment(\.letters, phone ? letters : Letters(words: 13, code: 11.5)).environment(\.plated, true).padding(phone ? 20 : 16)
    }
  }
}
