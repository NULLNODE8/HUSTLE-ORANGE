// swift-tools-version:5.9
import PackageDescription

let package = Package(
    name: "subtitle-ocr-mac",
    platforms: [.macOS(.v15)],
    targets: [
        .executableTarget(name: "SubOCR", path: "Sources/SubOCR"),
        .executableTarget(name: "SubTranslate", path: "Sources/SubTranslate"),
    ]
)
