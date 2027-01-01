// Shared by all of Hans's apps. Don't edit this copy in an app: change Website/help-tools/app-help
// and run Website/help-tools/app_help.py, which copies it to every app that has it.

import SwiftUI

/// The Markdown the help uses: headings, paragraphs, bullet and numbered lists (with indented lines
/// continuing an item), tables, code blocks and inline formatting (bold, italics, code, links). The words
/// searched for are highlighted, and each heading is an anchor that a ScrollViewReader can scroll to.
struct HelpMarkdown: View {
    let text: String
    /// The words searched for, highlighted wherever they appear; empty for none.
    var highlight: String = ""

    static func anchor(ofHeading index: Int) -> String { "heading-\(index)" }

    enum Block: Equatable {
        case heading(Int, String)
        case paragraph(String)
        case bullets([String])
        case numbered([String], start: Int)
        case table([[String]])
        case code(String)
    }

    var body: some View {
        VStack(alignment: .leading, spacing: 12) {
            let blocks = Self.blocks(of: text)
            let headings = Self.headingIndexes(of: blocks)
            ForEach(Array(blocks.enumerated()), id: \.offset) { offset, block in
                if let heading = headings[offset] {
                    view(of: block).id(Self.anchor(ofHeading: heading))
                } else {
                    view(of: block)
                }
            }
        }
        .textSelection(.enabled)
        .fixedSize(horizontal: false, vertical: true)
    }

    @ViewBuilder
    private func view(of block: Block) -> some View {
        switch block {
        case .heading(let level, let text):
            Text(inline(text))
                .font(level == 1 ? .largeTitle.bold() : level == 2 ? .title2.bold() : .headline)
                .padding(.top, level == 1 ? 0 : 6)
        case .paragraph(let text):
            Text(inline(text))
        case .bullets(let items):
            list(items.map { ("•", $0) })
        case .numbered(let items, let start):
            list(items.enumerated().map { ("\(start + $0.offset).", $0.element) })
        case .table(let rows):
            HelpTable(rows: rows, highlight: highlight).padding(.vertical, 4)
        case .code(let code):
            Text(Self.highlighted(AttributedString(code), highlight))
                .font(.system(.callout, design: .monospaced))
                .padding(10)
                .frame(maxWidth: .infinity, alignment: .leading)
                .background(.quaternary.opacity(0.5), in: RoundedRectangle(cornerRadius: 6))
        }
    }

    private func list(_ items: [(String, String)]) -> some View {
        VStack(alignment: .leading, spacing: 6) {
            ForEach(Array(items.enumerated()), id: \.offset) { _, item in
                HStack(alignment: .firstTextBaseline, spacing: 8) {
                    Text(item.0).monospacedDigit()
                    Text(inline(item.1))
                }
            }
        }
    }

    private func inline(_ text: String) -> AttributedString {
        Self.highlighted(Self.inline(text), highlight)
    }

    /// Block offset → the heading's number, counting the headings from 0 in order.
    static func headingIndexes(of blocks: [Block]) -> [Int: Int] {
        var indexes: [Int: Int] = [:]
        for (offset, block) in blocks.enumerated() {
            if case .heading = block { indexes[offset] = indexes.count }
        }
        return indexes
    }

    /// The colour of a match, a marker yellow that reads in light and dark.
    static let highlightColor = Color.yellow.opacity(0.45)

    /// The text with every occurrence of `query` marked, ignoring case and accents. It looks in the text as
    /// shown, so words split by emphasis (**Back Up** now) are found as they read.
    static func highlighted(_ text: AttributedString, _ query: String) -> AttributedString {
        let q = query.trimmingCharacters(in: .whitespacesAndNewlines)
        guard !q.isEmpty else { return text }
        var result = text
        var from = result.startIndex
        while from < result.endIndex,
              let range = result[from...].range(of: q, options: HelpBook.searchOptions) {
            result[range].backgroundColor = highlightColor
            from = range.upperBound
        }
        return result
    }

    static func blocks(of text: String) -> [Block] {
        var blocks: [Block] = []
        var paragraph: [String] = []
        var bullets: [String] = []
        var numbered: [String] = []
        var numberedStart = 1
        var table: [[String]] = []
        var code: [String]?

        func flush() {
            if !paragraph.isEmpty { blocks.append(.paragraph(paragraph.joined(separator: " "))); paragraph = [] }
            if !bullets.isEmpty { blocks.append(.bullets(bullets)); bullets = [] }
            if !numbered.isEmpty { blocks.append(.numbered(numbered, start: numberedStart)); numbered = [] }
            if !table.isEmpty { blocks.append(.table(table)); table = [] }
        }
        /// An indented line continues the last list item, also after a blank line.
        func continueItem(_ line: String) -> Bool {
            if !bullets.isEmpty { bullets[bullets.count - 1] += " " + line; return true }
            if !numbered.isEmpty { numbered[numbered.count - 1] += " " + line; return true }
            switch blocks.last {
            case .bullets(var items)?:
                items[items.count - 1] += "\n\n" + line
                blocks[blocks.count - 1] = .bullets(items)
            case .numbered(var items, let start)?:
                items[items.count - 1] += "\n\n" + line
                blocks[blocks.count - 1] = .numbered(items, start: start)
            default:
                return false
            }
            return true
        }

        for raw in text.split(separator: "\n", omittingEmptySubsequences: false) {
            let line = String(raw)
            let trimmed = line.trimmingCharacters(in: .whitespaces)
            if trimmed.hasPrefix("```") {
                if let lines = code {
                    blocks.append(.code(lines.joined(separator: "\n"))); code = nil
                } else {
                    flush(); code = []
                }
            } else if code != nil {
                code!.append(line)
            } else if trimmed.isEmpty {
                flush()
            } else if line.hasPrefix("#") {
                flush()
                let level = line.prefix { $0 == "#" }.count
                blocks.append(.heading(level, line.dropFirst(level).trimmingCharacters(in: .whitespaces)))
            } else if trimmed.hasPrefix("|") {
                if !paragraph.isEmpty || !bullets.isEmpty || !numbered.isEmpty {
                    let t = table; table = []; flush(); table = t
                }
                // `\|` is a | inside a cell.
                let cells = trimmed.replacingOccurrences(of: "\\|", with: "\u{1}")
                    .split(separator: "|", omittingEmptySubsequences: false)
                    .dropFirst().dropLast()
                    .map { $0.replacingOccurrences(of: "\u{1}", with: "|").trimmingCharacters(in: .whitespaces) }
                if !cells.allSatisfy({ $0.allSatisfy { $0 == "-" || $0 == ":" } }) { table.append(cells) }
            } else if line.hasPrefix("- ") {
                if !paragraph.isEmpty || !numbered.isEmpty { let b = bullets; bullets = []; flush(); bullets = b }
                bullets.append(String(line.dropFirst(2)))
            } else if let item = Self.numberedItem(line) {
                if !paragraph.isEmpty || !bullets.isEmpty { flush() }
                // The list goes on after an item with an indented paragraph.
                if numbered.isEmpty, case .numbered(let items, let start)? = blocks.last, start + items.count == item.number {
                    blocks.removeLast()
                    numbered = items
                    numberedStart = start
                }
                if numbered.isEmpty { numberedStart = item.number }
                numbered.append(item.text)
            } else if line.hasPrefix("  "), paragraph.isEmpty, continueItem(trimmed) {
                continue
            } else {
                if !bullets.isEmpty || !numbered.isEmpty { flush() }
                paragraph.append(trimmed)
            }
        }
        if let lines = code { blocks.append(.code(lines.joined(separator: "\n"))) }
        flush()
        return blocks
    }

    /// "3. Add your mice" → (3, "Add your mice").
    private static func numberedItem(_ line: String) -> (number: Int, text: String)? {
        let digits = line.prefix { $0.isNumber }
        guard !digits.isEmpty, digits.count <= 3, let number = Int(digits) else { return nil }
        let rest = line.dropFirst(digits.count)
        guard rest.hasPrefix(". ") else { return nil }
        return (number, String(rest.dropFirst(2)))
    }

    static func inline(_ text: String) -> AttributedString {
        (try? AttributedString(markdown: escapingAngleBrackets(text),
                               options: .init(interpretedSyntax: .inlineOnlyPreservingWhitespace)))
            ?? AttributedString(text)
    }

    /// Placeholders such as *<study> assessments.csv* are text, not HTML: `<` is escaped outside code.
    static func escapingAngleBrackets(_ text: String) -> String {
        var result = ""
        var inCode = false
        for character in text {
            if character == "`" { inCode.toggle() }
            if character == "<", !inCode { result += "\\<" } else { result.append(character) }
        }
        return result
    }
}

/// A table. On a narrow screen (an iPhone) up to three columns share the width; more columns, or a very
/// large text size, scroll sideways with columns of a readable width instead of being squeezed.
private struct HelpTable: View {
    let rows: [[String]]
    let highlight: String
    #if os(iOS)
    @Environment(\.horizontalSizeClass) private var sizeClass
    @Environment(\.dynamicTypeSize) private var textSize
    @ScaledMetric private var columnWidth = 170.0

    private var scrolls: Bool {
        sizeClass == .compact && ((rows.first?.count ?? 0) > 3 || textSize.isAccessibilitySize)
    }
    #endif

    var body: some View {
        #if os(iOS)
        if scrolls {
            ScrollView(.horizontal) { grid(columnWidth: min(columnWidth, 260)) }
        } else {
            grid(columnWidth: nil)
        }
        #else
        grid(columnWidth: nil)
        #endif
    }

    private func grid(columnWidth: CGFloat?) -> some View {
        Grid(alignment: .leadingFirstTextBaseline, horizontalSpacing: 16, verticalSpacing: 6) {
            ForEach(Array(rows.enumerated()), id: \.offset) { i, row in
                GridRow {
                    ForEach(Array(row.enumerated()), id: \.offset) { _, cell in
                        // An empty cell would make its row too high.
                        Text(HelpMarkdown.highlighted(HelpMarkdown.inline(cell.isEmpty ? " " : cell), highlight))
                            .fontWeight(i == 0 ? .semibold : .regular)
                            .frame(width: columnWidth, alignment: .leading)
                            .fixedSize(horizontal: false, vertical: true)
                    }
                }
                if i == 0 { Divider() }
            }
        }
    }
}
