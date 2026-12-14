import CoreML
import Foundation
import ImageIO
import Vision

struct RecognizedLine: Encodable {
    let text: String
    let confidence: Float
    let bounds: [CGFloat]
}

let bytes = FileHandle.standardInput.readDataToEndOfFile()
guard let image = CGImageSourceCreateWithData(bytes as CFData, nil),
      let metadata = CGImageSourceCopyPropertiesAtIndex(image, 0, nil) as? [CFString: Any],
      let width = metadata[kCGImagePropertyPixelWidth] as? Int,
      let height = metadata[kCGImagePropertyPixelHeight] as? Int,
      width > 0, width <= 10000, height > 0, height <= 10000, width * height <= 24_000_000
else {
    FileHandle.standardError.write(Data("unsupported image or dimensions\n".utf8))
    exit(2)
}
let orientationValue = metadata[kCGImagePropertyOrientation] as? UInt32 ?? 1
let orientation = CGImagePropertyOrientation(rawValue: orientationValue) ?? .up
let request = VNRecognizeTextRequest()
request.recognitionLevel = .accurate
request.usesLanguageCorrection = false
let handler = VNImageRequestHandler(data: bytes, orientation: orientation)
do {
    if #available(macOS 14.0, *) {
        for (stage, devices) in try request.supportedComputeStageDevices {
            if let cpu = devices.first(where: { device in
                if case .cpu = device { return true }
                return false
            }) {
                request.setComputeDevice(cpu, for: stage)
            }
        }
    }
    try handler.perform([request])
} catch {
    FileHandle.standardError.write(Data("Vision OCR unavailable: \(error)\n".utf8))
    exit(3)
}
let lines = (request.results ?? []).compactMap { observation -> RecognizedLine? in
    guard let candidate = observation.topCandidates(1).first else { return nil }
    let box = observation.boundingBox
    return RecognizedLine(text: candidate.string, confidence: candidate.confidence,
                          bounds: [box.minX, box.minY, box.width, box.height])
}
let encoder = JSONEncoder()
encoder.outputFormatting = [.sortedKeys]
FileHandle.standardOutput.write(try encoder.encode(lines))
