// Shared by all of Hans's apps. Don't edit this copy in an app: change Website/help-tools/app-help
// and run Website/help-tools/app_help.py, which copies it to every app that has it.

import Foundation

/// One topic of the help: a Markdown file.
struct HelpTopic: Identifiable, Hashable, Sendable {
    /// The file's name without .md: "adding-books".
    let id: String
    /// The topic's first line, without the #.
    let title: String
    let text: String
}

/// Topics under one heading of the list. No title: the topics stand on their own.
struct HelpGroup: Identifiable, Hashable, Sendable {
    let title: String?
    let topics: [HelpTopic]
    /// Never a topic's id: the list would select the group's title together with that topic.
    var id: String { "group: \(title ?? topics.first?.id ?? "")" }
}

/// Where a search found its words: one heading's piece of a topic.
struct HelpHit: Identifiable, Hashable, Sendable {
    /// A list row's id: the topic's id for its top, "adding-books#2" for its second heading inside it.
    let id: String
    let topicID: String
    /// 0 for the topic's own heading, then the headings inside it in order.
    let heading: Int
    /// The topic, and the heading inside it when there is one: "Adding books › Paste a link".
    let place: String
    let snippet: Snippet

    /// A line of text around the match; `match` keeps the help's own spelling of what was typed.
    struct Snippet: Hashable, Sendable {
        let before: String
        let match: String
        let after: String
    }

    static func id(topic: String, heading: Int) -> String {
        heading == 0 ? topic : "\(topic)#\(heading)"
    }

    /// "adding-books#2" → ("adding-books", 2); "adding-books" → ("adding-books", 0).
    static func location(of id: String) -> (topic: String, heading: Int) {
        let parts = id.split(separator: "#", maxSplits: 1)
        return (String(parts.first ?? ""), parts.count > 1 ? Int(parts[1]) ?? 0 : 0)
    }
}

/// The app's help: the Markdown topics in its `Help` folder. `index.md` gives their order, and their
/// groups (`## Group`). The website's help is made from the same files, so the two never disagree.
struct HelpBook: Sendable {
    let groups: [HelpGroup]
    var topics: [HelpTopic] { groups.flatMap(\.topics) }

    /// The help that comes with the app, so that it opens without internet too.
    static let bundled = HelpBook(folder: Bundle.main.url(forResource: "Help", withExtension: nil))

    init(groups: [HelpGroup]) { self.groups = groups }

    init(folder: URL?) {
        func read(_ name: String) -> String? {
            folder.flatMap { try? String(contentsOf: $0.appendingPathComponent("\(name).md"), encoding: .utf8) }
        }
        groups = Self.contents(of: read("index") ?? "").compactMap { title, names in
            let topics = names.compactMap { name in read(name).map { Self.topic(name, text: $0) } }
            return topics.isEmpty ? nil : HelpGroup(title: title, topics: topics)
        }
    }

    static func topic(_ name: String, text: String) -> HelpTopic {
        let first = text.split(separator: "\n").first.map(String.init) ?? name
        let title = first.drop { $0 == "#" }.trimmingCharacters(in: .whitespaces)
        return HelpTopic(id: name, title: title, text: text)
    }

    /// The groups of `index.md` with the names of their topics, as written there.
    static func contents(of index: String) -> [(title: String?, names: [String])] {
        var groups: [(title: String?, names: [String])] = [(nil, [])]
        for line in index.split(separator: "\n") {
            if line.hasPrefix("## ") {
                groups.append((line.dropFirst(3).trimmingCharacters(in: .whitespaces), []))
            } else if line.hasPrefix("- "), let open = line.range(of: "]("),
                      let close = line.range(of: ".md)"), open.upperBound <= close.lowerBound {
                groups[groups.count - 1].names.append(String(line[open.upperBound..<close.lowerBound]))
            }
        }
        return groups.filter { !$0.names.isEmpty }
    }

    /// The topic a link such as `filters.md` opens; nil for a link to a web page or an email address.
    static func topicID(of url: URL) -> String? {
        guard url.scheme == nil || url.isFileURL, url.pathExtension == "md" else { return nil }
        return url.deletingPathExtension().lastPathComponent
    }

    /// The place a link such as `saving.md#save-as` opens, for `find`: "saving#save-as".
    static func place(of url: URL) -> String? {
        topicID(of: url).map { topic in url.fragment().map { "\(topic)#\($0)" } ?? topic }
    }

    /// "saving#save-as": the topic, the number of that heading in it, and the heading. "saving": the topic's top.
    func find(_ place: String) -> (topic: HelpTopic, heading: Int, title: String)? {
        let parts = place.split(separator: "#", maxSplits: 1).map(String.init)
        guard let topic = topics.first(where: { $0.id == parts.first }) else { return nil }
        let titles = Self.pieces(of: topic.text).map(\.title)
        let heading = parts.count > 1 ? titles.firstIndex { Self.slug($0) == parts[1] } ?? 0 : 0
        return (topic, heading, heading == 0 ? topic.title : titles[heading])
    }

    /// No text between the topic's title and its first heading.
    static func startsWithHeading(_ text: String) -> Bool {
        pieces(of: text).first.map { $0.body.split(whereSeparator: \.isNewline).count <= 1 } ?? false
    }

    /// A heading's name in a link, the same as on the website: "Save As…" → "save-as".
    static func slug(_ heading: String) -> String {
        heading.decomposedStringWithCompatibilityMapping.unicodeScalars.filter(\.isASCII)
            .reduce(into: "") { $0.unicodeScalars.append($1) }
            .replacing(#/[^\w\s\-]/#, with: "").trimmingCharacters(in: .whitespaces).lowercased()
            .replacing(#/[\-\s]+/#, with: "-")
    }

    // MARK: Search

    /// Every piece of the help that holds the words, in reading order, with its place and a line of text
    /// around the first match. None for a blank query. Case, accents and Markdown's marks don't count.
    func hits(matching query: String) -> [HelpHit] {
        let q = query.trimmingCharacters(in: .whitespacesAndNewlines)
        guard !q.isEmpty else { return [] }
        return topics.flatMap { topic in
            Self.pieces(of: topic.text).enumerated().compactMap { index, piece -> HelpHit? in
                let text = Self.plain(piece.body)
                guard let range = text.range(of: q, options: Self.searchOptions) else { return nil }
                return HelpHit(id: HelpHit.id(topic: topic.id, heading: index), topicID: topic.id, heading: index,
                               place: index == 0 ? topic.title : "\(topic.title) › \(piece.title)",
                               snippet: Self.snippet(in: text, around: range))
            }
        }
    }

    static let searchOptions: String.CompareOptions = [.caseInsensitive, .diacriticInsensitive]

    /// A topic cut at its headings, counted as HelpMarkdown counts them, so a hit opens at its heading.
    static func pieces(of text: String) -> [(title: String, body: String)] {
        var pieces: [(title: String, body: String)] = []
        var inCode = false
        for raw in text.split(separator: "\n", omittingEmptySubsequences: false) {
            let line = String(raw)
            if line.trimmingCharacters(in: .whitespaces).hasPrefix("```") { inCode.toggle() }
            if !inCode, line.hasPrefix("#") {
                let title = line.drop { $0 == "#" }.trimmingCharacters(in: .whitespaces)
                // A heading may start with a number, "3. Paste a link", which is not a list.
                pieces.append((title.replacing(#/[*`]/#, with: ""), title))
            } else if !pieces.isEmpty {
                pieces[pieces.count - 1].body += "\n" + line
            }
        }
        return pieces
    }

    /// Markdown as prose: link targets and the marks of emphasis, code, headings, lists and tables gone,
    /// spaces collapsed.
    static func plain(_ markdown: String) -> String {
        markdown
            .replacingOccurrences(of: #"\[([^\]]*)\]\([^)]*\)"#, with: "$1", options: .regularExpression)
            .replacingOccurrences(of: #"\|\s*:?-{3,}:?\s*"#, with: " ", options: .regularExpression)
            .replacingOccurrences(of: #"(?m)^\s*(?:-|\d{1,3}\.)\s+"#, with: " ", options: .regularExpression)
            .replacingOccurrences(of: #"[*`#|]"#, with: "", options: .regularExpression)
            .replacingOccurrences(of: #"\s+"#, with: " ", options: .regularExpression)
            .trimmingCharacters(in: .whitespaces)
    }

    /// Up to `lead` characters before the match and `trail` after it, cut back to whole words, with an
    /// ellipsis where the text goes on.
    static func snippet(in text: String, around range: Range<String.Index>,
                        lead: Int = 40, trail: Int = 90) -> HelpHit.Snippet {
        let start = text.index(range.lowerBound, offsetBy: -lead, limitedBy: text.startIndex) ?? text.startIndex
        var before = String(text[start..<range.lowerBound])
        if start > text.startIndex {
            if let space = before.firstIndex(of: " ") { before = String(before[before.index(after: space)...]) }
            before = "…" + before
        }
        let end = text.index(range.upperBound, offsetBy: trail, limitedBy: text.endIndex) ?? text.endIndex
        var after = String(text[range.upperBound..<end])
        if end < text.endIndex {
            if let space = after.lastIndex(of: " ") { after = String(after[..<space]) }
            after += "…"
        }
        return HelpHit.Snippet(before: before, match: String(text[range]), after: after)
    }
}
