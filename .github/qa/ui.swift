import AppKit
import ApplicationServices

let args = Array(CommandLine.arguments.dropFirst())

func attr(_ element: AXUIElement, _ name: String) -> CFTypeRef? {
    var value: CFTypeRef?
    return AXUIElementCopyAttributeValue(element, name as CFString, &value) == .success ? value : nil
}
func text(_ element: AXUIElement, _ name: String) -> String { attr(element, name) as? String ?? "" }
func children(_ element: AXUIElement) -> [AXUIElement] { attr(element, kAXChildrenAttribute) as? [AXUIElement] ?? [] }
func frame(_ element: AXUIElement) -> CGRect {
    var point = CGPoint.zero
    var size = CGSize.zero
    if let value = attr(element, kAXPositionAttribute) { AXValueGetValue(value as! AXValue, .cgPoint, &point) }
    if let value = attr(element, kAXSizeAttribute) { AXValueGetValue(value as! AXValue, .cgSize, &size) }
    return CGRect(origin: point, size: size)
}
func label(_ element: AXUIElement) -> String {
    [kAXTitleAttribute, kAXValueAttribute, kAXDescriptionAttribute].map { text(element, $0) }.filter { !$0.isEmpty }.joined(separator: " | ")
}
func walk(_ element: AXUIElement, _ depth: Int, _ visit: (AXUIElement, Int) -> Void) {
    visit(element, depth)
    if depth < 12 { children(element).forEach { walk($0, depth + 1, visit) } }
}
func roots(_ pid: pid_t) -> [AXUIElement] {
    let app = AXUIElementCreateApplication(pid)
    var result = attr(app, kAXWindowsAttribute) as? [AXUIElement] ?? []
    // Pop-up menus hang off the application element, not off a window.
    result += children(app).filter { text($0, kAXRoleAttribute) == "AXMenu" }
    return result
}
func post(_ event: CGEvent?) {
    event?.post(tap: .cghidEventTap)
    usleep(60_000)
}

switch args[0] {
case "trusted":
    print(AXIsProcessTrusted())
case "dump":
    for root in roots(pid_t(args[1])!) {
        walk(root, 0) { element, depth in
            let rect = frame(element)
            print(String(repeating: " ", count: depth)
                + "\(text(element, kAXRoleAttribute)) [\(label(element))] \(Int(rect.midX)),\(Int(rect.midY))")
        }
    }
case "click":
    let point = CGPoint(x: Double(args[1])!, y: Double(args[2])!)
    for type in [CGEventType.mouseMoved, .leftMouseDown, .leftMouseUp] {
        post(CGEvent(mouseEventSource: nil, mouseType: type, mouseCursorPosition: point, mouseButton: .left))
    }
case "key":
    // key <virtual code> [cmd]
    for down in [true, false] {
        let event = CGEvent(keyboardEventSource: nil, virtualKey: CGKeyCode(args[1])!, keyDown: down)
        event?.flags = args.count > 2 ? .maskCommand : []
        post(event)
    }
case "type":
    for down in [true, false] {
        let event = CGEvent(keyboardEventSource: nil, virtualKey: 0, keyDown: down)
        let units = Array(args[1].utf16)
        event?.keyboardSetUnicodeString(stringLength: units.count, unicodeString: units)
        post(event)
    }
case "front":
    print(NSWorkspace.shared.frontmostApplication?.localizedName ?? "none")
case "windows":
    let list = CGWindowListCopyWindowInfo(.optionOnScreenOnly, kCGNullWindowID) as? [[String: Any]] ?? []
    for window in list where window[kCGWindowOwnerPID as String] as? Int == Int(args[1]) {
        let bounds = window[kCGWindowBounds as String] as! [String: Double]
        print(Int(bounds["X"]!), Int(bounds["Y"]!), Int(bounds["Width"]!), Int(bounds["Height"]!))
    }
case "screen":
    let screen = NSScreen.main!
    print(Int(screen.frame.width), Int(screen.frame.height), Int(screen.visibleFrame.minY), Int(screen.visibleFrame.maxX))
case "reducemotion":
    print(NSWorkspace.shared.accessibilityDisplayShouldReduceMotion)
default:
    exit(2)
}
