// SubOCR: video -> timed Korean subtitle segments, all Apple-native.
// AVFoundation frame sampling + Vision OCR (ko-KR, accurate).
// Usage: SubOCR <video> <out.segments.json> [fps]
// Strip geometry matches the Python pipeline (sample-channel burned-in subtitles).
import AVFoundation
import CoreGraphics
import Foundation
import Vision

struct Strip { let kind: String; let x, y, w, h: Double }
let strips = [
    Strip(kind: "dialogue", x: 0.15, y: 0.845, w: 0.70, h: 0.12),
    Strip(kind: "caption", x: 0.15, y: 0.775, w: 0.70, h: 0.075),
]

struct Segment: Codable {
    var start: Double
    var end: Double
    var kind: String
    var text: String
    var votes: Int
}

func normalize(_ s: String) -> String {
    s.split(whereSeparator: \.isWhitespace).joined(separator: " ")
        .trimmingCharacters(in: CharacterSet(charactersIn: " -–—→>|"))
}

func isNoise(_ s: String) -> Bool {
    let t = normalize(s)
    return t.filter(\.isLetter).count < 2
}

// Levenshtein ratio on space-stripped text, same idea as core.py similarity().
func similarity(_ a: String, _ b: String) -> Double {
    let x = Array(a.replacingOccurrences(of: " ", with: ""))
    let y = Array(b.replacingOccurrences(of: " ", with: ""))
    if x.isEmpty || y.isEmpty { return 0 }
    var prev = Array(0...y.count)
    for i in 1...x.count {
        var cur = [i] + Array(repeating: 0, count: y.count)
        for j in 1...y.count {
            cur[j] = min(prev[j] + 1, cur[j - 1] + 1,
                         prev[j - 1] + (x[i - 1] == y[j - 1] ? 0 : 1))
        }
        prev = cur
    }
    return 1.0 - Double(prev[y.count]) / Double(max(x.count, y.count))
}

func recognize(_ image: CGImage) -> String {
    let request = VNRecognizeTextRequest()
    request.recognitionLevel = .accurate
    request.recognitionLanguages = ["ko-KR"]
    request.usesLanguageCorrection = true
    let handler = VNImageRequestHandler(cgImage: image, options: [:])
    try? handler.perform([request])
    let lines = (request.results ?? [])
        .sorted { $0.boundingBox.minX < $1.boundingBox.minX }
        .compactMap { $0.topCandidates(1).first?.string }
    return normalize(lines.joined(separator: " "))
}

func merge(samples: [(time: Double, kind: String, text: String)],
           interval: Double) -> [Segment] {
    var done: [Segment] = []
    var open: [String: (seg: Segment, votes: [String])] = [:]
    func close(_ kind: String) {
        guard let entry = open.removeValue(forKey: kind) else { return }
        var seg = entry.seg
        let counts = Dictionary(entry.votes.map { ($0, 1) }, uniquingKeysWith: +)
        seg.text = counts.max { ($0.value, $0.key.count) < ($1.value, $1.key.count) }!.key
        seg.votes = entry.votes.count
        if seg.end - seg.start >= 0.75 { done.append(seg) }
    }
    for sample in samples {
        if isNoise(sample.text) { continue }
        if var entry = open[sample.kind],
           similarity(entry.votes.last!, sample.text) >= 0.72,
           sample.time - entry.seg.end <= interval * 2.5 {
            entry.seg.end = sample.time + interval
            entry.votes.append(sample.text)
            open[sample.kind] = entry
        } else {
            close(sample.kind)
            open[sample.kind] = (
                Segment(start: sample.time, end: sample.time + interval,
                        kind: sample.kind, text: sample.text, votes: 1),
                [sample.text])
        }
    }
    for kind in Array(open.keys) { close(kind) }
    return done.sorted { ($0.start, $0.kind) < ($1.start, $1.kind) }
}

let args = CommandLine.arguments
guard args.count >= 3 else {
    FileHandle.standardError.write("usage: SubOCR <video> <out.segments.json> [fps]\n".data(using: .utf8)!)
    exit(2)
}
let fps = args.count > 3 ? (Double(args[3]) ?? 2.0) : 2.0
let asset = AVURLAsset(url: URL(fileURLWithPath: args[1]))
let duration = try await asset.load(.duration).seconds
let generator = AVAssetImageGenerator(asset: asset)
generator.appliesPreferredTrackTransform = true
generator.requestedTimeToleranceBefore = CMTime(seconds: 0.1, preferredTimescale: 600)
generator.requestedTimeToleranceAfter = CMTime(seconds: 0.1, preferredTimescale: 600)

var samples: [(time: Double, kind: String, text: String)] = []
let frameCount = Int(duration * fps)
for i in 0..<frameCount {
    let t = Double(i) / fps
    let time = CMTime(seconds: t, preferredTimescale: 600)
    guard let frame = try? await generator.image(at: time).image else { continue }
    let fw = Double(frame.width), fh = Double(frame.height)
    for strip in strips {
        let rect = CGRect(x: strip.x * fw, y: strip.y * fh,
                          width: strip.w * fw, height: strip.h * fh)
        guard let crop = frame.cropping(to: rect) else { continue }
        samples.append((t, strip.kind, recognize(crop)))
    }
    if i % 200 == 0 {
        FileHandle.standardError.write("frame \(i)/\(frameCount)\n".data(using: .utf8)!)
    }
}

let segments = merge(samples: samples, interval: 1.0 / fps)
let encoder = JSONEncoder()
encoder.outputFormatting = [.prettyPrinted, .withoutEscapingSlashes]
try encoder.encode(segments).write(to: URL(fileURLWithPath: args[2]))
print("segments: \(segments.count)")
