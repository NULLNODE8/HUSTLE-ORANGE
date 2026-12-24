// SubTranslate: segments.json -> zh.txt via Apple Translation (on-device).
// Apple Translation is SwiftUI-bound, so this is a tiny app that does its
// work in translationTask, writes the file, and exits.
// Usage: SubTranslate <in.segments.json> <out.zh.txt>
// First run may prompt to download the ko -> zh-Hant language pack.
import Foundation
import SwiftUI
import Translation

struct SegmentIn: Decodable {
    var start: Double
    var end: Double
    var kind: String
    var text: String
}

@main
struct SubTranslateApp: App {
    var body: some Scene {
        WindowGroup {
            ContentView()
        }
    }
}

struct ContentView: View {
    @State private var status = "translating…"

    var body: some View {
        Text(status)
            .frame(width: 320, height: 80)
            .translationTask(
                source: Locale.Language(identifier: "ko"),
                target: Locale.Language(identifier: "zh-Hant")
            ) { session in
                await run(session: session)
            }
    }

    func run(session: TranslationSession) async {
        let args = CommandLine.arguments
        guard args.count >= 3,
              let data = try? Data(contentsOf: URL(fileURLWithPath: args[1])),
              let segments = try? JSONDecoder().decode([SegmentIn].self, from: data)
        else {
            status = "usage: SubTranslate <in.segments.json> <out.zh.txt>"
            return
        }
        do {
            let requests = segments.enumerated().map { index, seg in
                TranslationSession.Request(sourceText: seg.text,
                                           clientIdentifier: String(index))
            }
            var results = Array(repeating: "", count: segments.count)
            for try await response in session.translate(batch: requests) {
                if let id = response.clientIdentifier, let index = Int(id) {
                    results[index] = response.targetText
                }
            }
            try results.joined(separator: "\n")
                .write(toFile: args[2], atomically: true, encoding: .utf8)
            status = "done: \(results.count) lines"
            NSApplication.shared.terminate(nil)
        } catch {
            status = "error: \(error.localizedDescription)"
        }
    }
}
