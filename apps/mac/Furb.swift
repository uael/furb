import AppKit

/// `furb page` beside the window: lines of JSON both ways, on a thread of their own, so a long one holds up no frame.
nonisolated final class Furb: @unchecked Sendable {
  private let program = Process(), into = Pipe(), from = Pipe(), wrong = Pipe(), says = DispatchQueue(label: "furb says")
  static var path: String { ProcessInfo.processInfo.environment["FURB"] ?? FileManager.default.homeDirectoryForCurrentUser.appending(path: ".local/bin/furb").path }

  /// By its session, one that begins before the window, which takes longer than its answer.
  @MainActor static var early: [String: Furb] = [:]
  private var came: [Act] = [], lock = NSLock()
  @MainActor var heard: ((Act) -> Void)? { didSet { gives() } }
  @MainActor private func gives() { if let heard { lock.withLock { defer { came = [] }; return came }.forEach(heard) } }
  init(_ session: String) {
    program.executableURL = URL(fileURLWithPath: Furb.path)
    program.arguments = ["page"] + (session.isEmpty ? [] : [session])
    program.currentDirectoryURL = FileManager.default.homeDirectoryForCurrentUser
    program.standardInput = into; program.standardOutput = from; program.standardError = wrong
    let tells: @Sendable ([Act]) -> Void = { [self] acts in lock.withLock { came += acts }; DispatchQueue.main.async { self.gives() } }
    do { try program.run() } catch { tells([.ended("furb does not start: \(error.localizedDescription) \(Furb.path)")]); return }
    let thread = Thread { [self] in
      var rest = Data()
      // With no pool for each turn the thread keeps all it read.
      while autoreleasepool(invoking: {
        let more = from.fileHandleForReading.availableData; rest.append(more)
        guard let end = rest.lastIndex(of: 10) else { return !more.isEmpty }
        let acts = rest[..<end].split(separator: 10).compactMap { Act(line: Data($0)) }
        rest = Data(rest[(end + 1)...])
        tells(acts); return true
      }) {}
      let why = String(decoding: wrong.fileHandleForReading.availableData.suffix(2000), as: UTF8.self).trimmingCharacters(in: .whitespacesAndNewlines)
      program.waitUntilExit()
      tells([.ended(why.isEmpty && program.terminationStatus != 0 ? "furb ended" : why)])  // it says nothing when it was asked to close
    }
    thread.qualityOfService = .userInteractive
    thread.start()
  }
  static let last = DispatchGroup()  // what is not said yet, for which a quit waits
  func says(_ line: Data) { says.async(group: Furb.last) { [self] in try? into.fileHandleForWriting.write(contentsOf: line) } }
  @MainActor func ends() { heard = nil; says.async { [self] in try? into.fileHandleForWriting.close() } }
}
