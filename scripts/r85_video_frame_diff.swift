import Foundation
import AVFoundation
import AppKit

let args = CommandLine.arguments
guard args.count >= 4 else { print("usage: extract in.mp4 outprefix n"); exit(1) }
let url = URL(fileURLWithPath: args[1])
let prefix = args[2]
let n = Int(args[3]) ?? 6
let asset = AVURLAsset(url: url)
let gen = AVAssetImageGenerator(asset: asset)
gen.appliesPreferredTrackTransform = true
gen.requestedTimeToleranceBefore = .zero
gen.requestedTimeToleranceAfter = .zero
gen.maximumSize = CGSize(width: 256, height: 256)
let dur = CMTimeGetSeconds(asset.duration)
for i in 0..<n {
    let t = dur * Double(i) / Double(max(n-1,1))
    let time = CMTime(seconds: min(t, dur-0.01), preferredTimescale: 600)
    do {
        let cg = try gen.copyCGImage(at: time, actualTime: nil)
        let rep = NSBitmapImageRep(cgImage: cg)
        if let data = rep.representation(using: .png, properties: [:]) {
            let p = "\(prefix)-\(i).png"
            try data.write(to: URL(fileURLWithPath: p))
            print("wrote \(p) \(cg.width)x\(cg.height)")
        }
    } catch { print("frame \(i) failed: \(error)") }
}
