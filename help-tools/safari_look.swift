import WebKit
import AppKit
// Looks at pages with Safari's own engine: a picture of each, and whether it fits the width.
//   swiftc -O help-tools/safari_look.swift -o /tmp/safari_look
//   /tmp/safari_look 375 <folder for the pictures> http://localhost:8765/colander/ ...
// "page" larger than the width you gave means the page scrolls sideways: wrong. "tables" are the widths of the
// columns; lines1 is the most lines a text in the first column takes.
final class Shot: NSObject, WKNavigationDelegate {
  let view: WKWebView; var urls: [String]; let out: String
  init(_ w: Double, _ out: String, _ urls: [String]) { view = WKWebView(frame: NSRect(x: 0, y: 0, width: w, height: 1000)); self.urls = urls; self.out = out; super.init(); view.navigationDelegate = self; next() }
  func next() { guard let u = urls.first else { exit(0) }; view.load(URLRequest(url: URL(string: u)!, cachePolicy: .reloadIgnoringLocalCacheData)) }
  func webView(_ v: WKWebView, didFinish n: WKNavigation!) {
    let js = "(() => { const t = document.querySelector('article table'); if (t) t.scrollIntoView(); return JSON.stringify({page: document.documentElement.scrollWidth, tables: [...document.querySelectorAll('article table')].map(t => [...t.rows[0].cells].map(c => Math.round(c.offsetWidth)).join('/') + ' lines1=' + Math.max(...[...t.rows].map(r => { const g = document.createRange(); g.selectNodeContents(r.cells[0]); return new Set([...g.getClientRects()].map(q => Math.round(q.top / 12))).size })))}) })()"
    v.evaluateJavaScript(js) { r, _ in
      print(self.urls[0].split(separator: "/").suffix(2).joined(separator: "/"), r ?? "")
      DispatchQueue.main.asyncAfter(deadline: .now() + 0.4) { v.takeSnapshot(with: nil) { i, _ in
        if let i, let d = i.tiffRepresentation, let p = NSBitmapImageRep(data: d)?.representation(using: .png, properties: [:]) { try? p.write(to: URL(fileURLWithPath: self.out + "/" + self.urls[0].split(separator: "/").last! + "-\(Int(v.frame.width)).png")) }
        self.urls.removeFirst(); self.next() } } } }
}
let a = CommandLine.arguments
NSApplication.shared.setActivationPolicy(.prohibited)
let s = Shot(Double(a[1])!, a[2], Array(a.dropFirst(3)))
NSApplication.shared.run()
