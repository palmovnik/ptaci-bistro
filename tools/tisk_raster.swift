// PDF → tiskové PDF bez průhlednosti: každá strana vykreslená jako obraz (DPI), stejná velikost stránky (měřítko 1:1 zůstává).
// Důvod: tiskárny/RIP v copy centrech převádějí průhledné plochy (plexi, zrní) jinak než zbytek → světlé obdélníky.
import Foundation
import CoreGraphics
import ImageIO
import UniformTypeIdentifiers
let a = CommandLine.arguments
let src = URL(fileURLWithPath: a[1]), dst = URL(fileURLWithPath: a[2])
let dpi = Double(a.count > 3 ? a[3] : "450")!
let s = dpi / 72.0
guard let doc = CGPDFDocument(src as CFURL) else { fatalError("nelze otevřít") }
var box0 = CGRect.zero
guard let ctx = CGContext(dst as CFURL, mediaBox: &box0, nil) else { fatalError("nelze zapsat") }
let cs = CGColorSpace(name: CGColorSpace.sRGB)!
for i in 1...doc.numberOfPages {
    let p = doc.page(at: i)!
    var box = p.getBoxRect(.mediaBox)
    let w = Int((box.width * s).rounded()), h = Int((box.height * s).rounded())
    let bc = CGContext(data: nil, width: w, height: h, bitsPerComponent: 8, bytesPerRow: 0, space: cs, bitmapInfo: CGImageAlphaInfo.noneSkipLast.rawValue)!
    bc.setFillColor(CGColor(red: 1, green: 1, blue: 1, alpha: 1)); bc.fill(CGRect(x: 0, y: 0, width: w, height: h))
    bc.interpolationQuality = .high; bc.setShouldAntialias(true)
    bc.scaleBy(x: CGFloat(s), y: CGFloat(s)); bc.translateBy(x: -box.origin.x, y: -box.origin.y)
    bc.drawPDFPage(p)
    let img = bc.makeImage()!
    // JPEG kvalita 0.92 kvůli velikosti
    let data = NSMutableData()
    let d = CGImageDestinationCreateWithData(data, UTType.jpeg.identifier as CFString, 1, nil)!
    CGImageDestinationAddImage(d, img, [kCGImageDestinationLossyCompressionQuality: 0.92] as CFDictionary)
    CGImageDestinationFinalize(d)
    let jimg = CGImage(jpegDataProviderSource: CGDataProvider(data: data)!, decode: nil, shouldInterpolate: true, intent: .defaultIntent)!
    let mb = CGRect(x: 0, y: 0, width: box.width, height: box.height)
    ctx.beginPage(mediaBox: &box)
    ctx.draw(jimg, in: CGRect(x: box.origin.x, y: box.origin.y, width: mb.width, height: mb.height))
    ctx.endPage()
}
ctx.closePDF()
print(a[2], doc.numberOfPages)
