import Foundation
import AVFoundation
import AppKit

// Self-contained frame comparator: no numpy/PIL. Extracts n evenly-spaced frames
// from two mp4s at 128x72, compares pixel-by-pixel, prints mean/max/p99.
func frames(_ path: String, _ n: Int) -> [[UInt8]] {
    let url = URL(fileURLWithPath: path)
    let asset = AVURLAsset(url: url)
    let gen = AVAssetImageGenerator(asset: asset)
    gen.appliesPreferredTrackTransform = true
    gen.requestedTimeToleranceBefore = .zero
    gen.requestedTimeToleranceAfter = .zero
    gen.maximumSize = CGSize(width: 128, height: 72)
    let dur = CMTimeGetSeconds(asset.duration)
    var out: [[UInt8]] = []
    for i in 0..<n {
        let t = dur * Double(i) / Double(max(n-1,1))
        let time = CMTime(seconds: min(t, dur-0.01), preferredTimescale: 600)
        let cg = try! gen.copyCGImage(at: time, actualTime: nil)
        let rep = NSBitmapImageRep(cgImage: cg)
        var px: [UInt8] = []
        for y in 0..<rep.pixelsHigh {
            for x in 0..<rep.pixelsWide {
                if let c = rep.colorAt(x: x, y: y) {
                    px.append(UInt8((c.redComponent*255).rounded()))
                    px.append(UInt8((c.greenComponent*255).rounded()))
                    px.append(UInt8((c.blueComponent*255).rounded()))
                }
            }
        }
        out.append(px)
    }
    return out
}

let a = CommandLine.arguments[1]
let b = CommandLine.arguments[2]
let n = Int(CommandLine.arguments[3]) ?? 6
let fa = frames(a, n), fb = frames(b, n)
var allIdentical = true
for i in 0..<n {
    var diffs: [Int] = []
    for j in 0..<min(fa[i].count, fb[i].count) {
        diffs.append(abs(Int(fa[i][j]) - Int(fb[i][j])))
    }
    diffs.sort()
    let sum = diffs.reduce(0,+)
    let mean = Double(sum)/Double(diffs.count)
    let mx = diffs.last ?? 0
    let p99 = diffs[min(Int(Double(diffs.count)*0.99), diffs.count-1)]
    if mx > 0 { allIdentical = false }
    print(String(format: "frame %d: mean=%.3f max=%d p99=%d identical=%@", i, mean, mx, p99, mx==0 ? "YES":"NO"))
}
print("ALL_IDENTICAL=\(allIdentical)")
