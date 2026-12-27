import AppKit

/// `furb page` beside the window: lines of JSON both ways, read on a thread of their own, so a long one never holds up a frame.
nonisolated final class Furb: @unchecked Sendable {
  private let program = Process(), into = Pipe(), from = Pipe(), wrong = Pipe(), says = DispatchQueue(label: "furb says")
  static var path: String { ProcessInfo.processInfo.environment["FURB"] ?? FileManager.default.homeDirectoryForCurrentUser.appending(path: ".local/bin/furb").path }

  init(_ session: String, heard: @escaping @MainActor @Sendable ([Act]) -> Void) {
    program.executableURL = URL(fileURLWithPath: Furb.path)
    program.arguments = ["page"] + (session.isEmpty ? [] : [session])
    program.currentDirectoryURL = FileManager.default.homeDirectoryForCurrentUser
    program.standardInput = into; program.standardOutput = from; program.standardError = wrong
    let tells: @Sendable ([Act]) -> Void = { acts in DispatchQueue.main.async { MainActor.assumeIsolated { heard(acts) } } }
    do { try program.run() } catch { tells([.ended("furb does not start: \(error.localizedDescription) \(Furb.path)")]); return }
    let thread = Thread { [self] in
      var rest = Data()
      while case let more = from.fileHandleForReading.availableData, !more.isEmpty {
        rest.append(more)
        guard let end = rest.lastIndex(of: 10) else { continue }
        let acts = rest[..<end].split(separator: 10).compactMap { Act(line: Data($0)) }
        rest = Data(rest[(end + 1)...])
        if !acts.isEmpty { tells(acts) }
      }
      let why = String(decoding: wrong.fileHandleForReading.availableData.suffix(2000), as: UTF8.self).trimmingCharacters(in: .whitespacesAndNewlines)
      program.waitUntilExit()
      // It says nothing when it was asked to close.
      tells([.ended(why.isEmpty && program.terminationStatus != 0 ? "furb ended" : why)])
    }
    thread.qualityOfService = .userInteractive
    thread.start()
  }
  /// What is not said yet, for which a quit waits.
  static let last = DispatchGroup()
  func says(_ line: Data) { says.async(group: Furb.last) { [self] in try? into.fileHandleForWriting.write(contentsOf: line) } }
  func ends() { says.async { [self] in try? into.fileHandleForWriting.close() } }
}
