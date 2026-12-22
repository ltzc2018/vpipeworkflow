import Foundation
import AVFoundation
let args = CommandLine.arguments
guard args.count >= 3 else { print("usage: pcmdump in.mp4 out.pcm"); exit(1) }
let asset = AVURLAsset(url: URL(fileURLWithPath: args[1]))
guard let track = asset.tracks(withMediaType: .audio).first else { print("no audio"); exit(2) }
let reader = try! AVAssetReader(asset: asset)
let settings: [String: Any] = [AVFormatIDKey: kAudioFormatLinearPCM, AVLinearPCMBitDepthKey: 16, AVLinearPCMIsFloatKey: false, AVLinearPCMIsBigEndianKey: false, AVLinearPCMIsNonInterleaved: false]
let out = try! AVAssetReaderTrackOutput(track: track, outputSettings: settings)
reader.add(out); reader.startReading()
var data = Data()
while let sb = out.copyNextSampleBuffer() {
    if let bb = CMSampleBufferGetDataBuffer(sb) {
        var len = 0; var ptr: UnsafeMutablePointer<Int8>? = nil
        CMBlockBufferGetDataPointer(bb, atOffset: 0, lengthAtOffsetOut: nil, totalLengthOut: &len, dataPointerOut: &ptr)
        if let p = ptr { data.append(UnsafeBufferPointer(start: p, count: len)) }
    }
}
try! data.write(to: URL(fileURLWithPath: args[2]))
print("wrote \(args[2]) \(data.count) bytes")
