// Shared by all of Hans's apps. Don't edit this copy in an app: change Website/help-tools/app-help
// and run Website/help-tools/app_help.py, which copies it to every app that has it.

import SwiftUI

/// Opens the help on a topic, from anywhere in the app: ask for it here, then open the window or sheet.
@MainActor @Observable
final class HelpNavigation {
    static let shared = HelpNavigation()
    /// The place asked for, until the help shows it.
    fileprivate(set) var requested: String?

    /// A topic, "saving", or a heading in it, "saving#save-as".
    func open(_ place: String) { requested = place }
}

/// The help: a window on the Mac (Help → … Help), a sheet on iPhone and iPad (`helpSheet`). The topics in
/// groups at the left with a search above them, the chosen topic at the right; on iPhone the topic opens
/// over the list. Searching lists hits instead of topics: one per heading that holds the words, with its
/// place and a line of text. The chosen hit opens at its heading, with the words highlighted.
struct HelpWindow: View {
    static let id = "help"

    /// "Shelfellows Help"
    let title: String
    var book = HelpBook.bundled
    /// What an app shows below the text of a topic, such as pictures; nil for none.
    var below: (HelpTopic) -> AnyView? = { _ in nil }

    private let navigation = HelpNavigation.shared
    @State private var selection: String?
    /// A topic opened by a link or a button, to be scrolled into view in the list.
    @State private var reveal: String?
    /// The heading ("saving#2") a link or a button opened, as long as that topic is shown.
    @State private var jump: String?
    @State private var query = ""
    #if os(iOS)
    @Environment(\.horizontalSizeClass) private var sizeClass
    @Environment(\.dismiss) private var dismiss
    #endif

    private var searching: Bool { !query.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty }

    /// On iPhone a chosen topic covers the list, so nothing is chosen for the person.
    private var choosesForThePerson: Bool {
        #if os(iOS)
        sizeClass != .compact
        #else
        true
        #endif
    }

    var body: some View {
        let hits = book.hits(matching: query)
        NavigationSplitView {
            ScrollViewReader { proxy in
                List(selection: $selection) {
                    if searching {
                        ForEach(hits) { HelpHitRow(hit: $0).tag($0.id) }
                    } else {
                        ForEach(book.groups) { group in
                            if let title = group.title {
                                Section(title) { rows(group.topics) }
                            } else {
                                rows(group.topics)
                            }
                        }
                    }
                }
                .onChange(of: reveal) { scroll(with: proxy) }
                .onAppear { scroll(with: proxy) }
            }
            .navigationSplitViewColumnWidth(min: 200, ideal: 240)
            .overlay {
                if searching, hits.isEmpty { ContentUnavailableView.search(text: query) }
            }
            #if os(iOS)
            .navigationTitle(title)
            .navigationBarTitleDisplayMode(.inline)
            .toolbar { if sizeClass == .compact { done } }
            #endif
        } detail: {
            let place = HelpHit.location(of: jump ?? selection ?? "")
            if let topic = book.topics.first(where: { $0.id == place.topic }) {
                HelpTopicView(topic: topic, highlight: searching ? query : "", heading: place.heading, below: below(topic))
                    #if os(iOS)
                    .toolbar { done }
                    #endif
            } else {
                ContentUnavailableView("Choose a topic", systemImage: "book")
            }
        }
        .navigationTitle(title)
        .searchable(text: $query, placement: .sidebar, prompt: "Search Help")
        .onChange(of: query) { searched() }
        .onChange(of: selection) {
            if let jump, HelpHit.location(of: jump).topic != selection { self.jump = nil }
        }
        .onChange(of: navigation.requested, initial: true) { openRequested() }
        .environment(\.openURL, OpenURLAction { url in
            // A link to another topic opens it here; web and mail links open as usual.
            guard let place = HelpBook.place(of: url) else { return .systemAction }
            show(place)
            return .handled
        })
        #if os(macOS)
        .frame(minWidth: 720, minHeight: 480)
        #endif
    }

    #if os(iOS)
    /// On iPhone on the list and on a topic, which covers it; on iPad only beside the topic.
    private var done: some ToolbarContent {
        ToolbarItem(placement: .confirmationAction) { Button("Done") { dismiss() } }
    }
    #endif

    private func openRequested() {
        if let place = navigation.requested {
            navigation.requested = nil
            show(place)
        } else if selection == nil, choosesForThePerson {
            selection = book.topics.first?.id
        }
    }

    private func show(_ place: String) {
        guard let found = book.find(place) else { return }
        query = ""
        // A heading right below the title: the topic opens at its top, with both in view.
        let atTop = found.heading == 0 || (found.heading == 1 && HelpBook.startsWithHeading(found.topic.text))
        jump = atTop ? nil : HelpHit.id(topic: found.topic.id, heading: found.heading)
        selection = found.topic.id
        reveal = found.topic.id
    }

    private func searched() {
        if searching { jump = nil }
        guard searching else {
            // Back to the topics: the topic of the chosen hit stays open, and comes into view in the list.
            if let selection {
                let topic = HelpHit.location(of: selection).topic
                self.selection = topic
                reveal = topic
            }
            return
        }
        guard choosesForThePerson else { return }
        // The chosen hit stays while it still holds the words; otherwise the first hit. With no hit, the page stays.
        let hits = book.hits(matching: query)
        if let first = hits.first, !hits.contains(where: { $0.id == selection }) { selection = first.id }
    }

    private func scroll(with proxy: ScrollViewProxy) {
        guard let topic = reveal else { return }
        reveal = nil
        // After the list has laid out its rows, also when the window has just opened.
        DispatchQueue.main.async { withAnimation { proxy.scrollTo(topic) } }
    }

    private func rows(_ topics: [HelpTopic]) -> some View {
        // A long title goes on below, instead of being cut off.
        ForEach(topics) { Text($0.title).lineLimit(3).tag($0.id) }
    }
}

/// A hit of a search: where it is, and a line of text with the words highlighted.
private struct HelpHitRow: View {
    let hit: HelpHit

    var body: some View {
        VStack(alignment: .leading, spacing: 3) {
            Text(hit.place).fontWeight(.semibold).lineLimit(2)
            Text(snippet).font(.callout).foregroundStyle(.secondary).lineLimit(3)
        }
        .padding(.vertical, 2)
    }

    private var snippet: AttributedString {
        var match = AttributedString(hit.snippet.match)
        match.backgroundColor = HelpMarkdown.highlightColor
        match.foregroundColor = .primary
        return AttributedString(hit.snippet.before) + match + AttributedString(hit.snippet.after)
    }
}

/// One topic. While searching, the words are highlighted and it opens at the heading of the chosen hit.
private struct HelpTopicView: View {
    let topic: HelpTopic
    let highlight: String
    /// The heading to show first: 0 for the top.
    let heading: Int
    let below: AnyView?
    private static let top = "top"

    var body: some View {
        ScrollViewReader { proxy in
            ScrollView {
                VStack(alignment: .leading, spacing: 20) {
                    HelpMarkdown(text: topic.text, highlight: highlight)
                    below
                }
                .padding(24)
                .frame(maxWidth: 720, alignment: .leading)
                .frame(maxWidth: .infinity, alignment: .leading)
                .id(Self.top)
            }
            .onAppear { if heading > 0 { scroll(with: proxy) } }
            .onChange(of: heading) { scroll(with: proxy) }
        }
        // Each topic starts at its top, or at the chosen hit's heading.
        .id(topic.id)
        #if os(iOS)
        .navigationTitle("")
        .navigationBarTitleDisplayMode(.inline)
        #endif
    }

    private func scroll(with proxy: ScrollViewProxy) {
        let anchor = heading == 0 ? Self.top : HelpMarkdown.anchor(ofHeading: heading)
        // After the topic has laid out, also when it has just been opened.
        DispatchQueue.main.async { proxy.scrollTo(anchor, anchor: .top) }
    }
}

#if os(iOS)
extension View {
    /// The help on iPhone and iPad: over the screen one is on, and on iPad as large as a page.
    func helpSheet(_ title: String, isPresented: Binding<Bool>) -> some View {
        sheet(isPresented: isPresented) { HelpWindow(title: title).presentationSizing(.page) }
    }
}
#endif
