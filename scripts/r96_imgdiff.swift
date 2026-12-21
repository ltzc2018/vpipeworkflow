import Foundation
import CoreGraphics
import ImageIO

func load(_ p: String) -> (Int, Int, [UInt8])? {
    guard let src = CGImageSourceCreateWithURL(URL(fileURLWithPath: p) as CFURL, nil),
          let img = CGImageSourceCreateImageAtIndex(src, 0, nil) else { return nil }
    let w = img.width, h = img.height
    var buf = [UInt8](repeating: 0, count: w*h*4)
    let cs = CGColorSpace(name: CGColorSpace.sRGB)!
    guard let ctx = CGContext(data: &buf, width: w, height: h, bitsPerComponent: 8, bytesPerRow: w*4,
                              space: cs, bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue) else { return nil }
    ctx.draw(img, in: CGRect(x: 0, y: 0, width: w, height: h))
    return (w, h, buf)
}

let a = CommandLine.arguments[1], b = CommandLine.arguments[2]
guard let A = load(a), let B = load(b) else { print("load fail"); exit(2) }
guard A.0 == B.0, A.1 == B.1 else { print("size mismatch \(A.0)x\(A.1) vs \(B.0)x\(B.1)"); exit(3) }
var sum = 0.0, maxd = 0, n = 0, changed = 0
var hist = [Int](repeating: 0, count: 256)
for i in stride(from: 0, to: A.2.count, by: 4) {
    for c in 0..<3 {
        let d = abs(Int(A.2[i+c]) - Int(B.2[i+c]))
        sum += Double(d); maxd = max(maxd, d); n += 1
        hist[d] += 1
        if d > 0 { changed += 1 }
    }
}
let mean = sum / Double(n)
let p99 = { () -> Int in let t = Int(Double(n) * 0.99); var acc = 0; for (d,c) in hist.enumerated() { acc += c; if acc >= t { return d } }; return 255 }()
print(String(format: "%dx%d meanAbs=%.3f p99=%d max=%d changedPct=%.2f", A.0, A.1, mean, p99, maxd, Double(changed)/Double(n)*100))
