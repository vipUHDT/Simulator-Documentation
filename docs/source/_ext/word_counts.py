
import re
from collections import defaultdict
from pathlib import Path

import yaml
from docutils import nodes
from sphinx.util.docutils import SphinxDirective


class WordCounts(SphinxDirective):
    has_content = False

    def run(self):
        return [
            nodes.container(classes=["word-counts-placeholder"])
        ]


# Nodes whose text is code, math or markup rather than prose.
# Anything inside one of these is left out of the word count.
EXCLUDED_NODES = (
    nodes.literal_block,   # fenced code blocks
    nodes.literal,         # inline `code`
    nodes.doctest_block,
    nodes.math,            # inline $math$
    nodes.math_block,      # $$ display math $$
    nodes.raw,
    nodes.comment,
)

WORD_PATTERN = re.compile(r"\b\w+(?:['’-]\w+)*\b")


def is_excluded(node):
    """Return True if the node sits inside code, math or markup."""

    parent = node.parent

    while parent is not None:
        if isinstance(parent, EXCLUDED_NODES):
            return True
        # Skip the "Author | Word Count" line added to each page.
        if "page-metadata" in parent.get("classes", []):
            return True
        parent = parent.parent

    return False


def count_words(doctree):
    """Count rendered prose, excluding code, math and markup."""

    text = " ".join(
        str(node)
        for node in doctree.findall(nodes.Text)
        if not is_excluded(node)
    )

    return len(WORD_PATTERN.findall(text))


def get_page_authors(app, docname):
    """Read authors from the Markdown YAML front matter."""

    path = Path(app.env.doc2path(docname))

    if path.suffix.lower() != ".md":
        return []

    lines = path.read_text(
        encoding="utf-8-sig"
    ).splitlines()

    if not lines or lines[0].strip() != "---":
        return []

    try:
        closing = next(
            i for i in range(1, len(lines))
            if lines[i].strip() == "---"
        )
    except StopIteration:
        return []

    metadata = yaml.safe_load(
        "\n".join(lines[1:closing])
    ) or {}

    if not isinstance(metadata, dict):
        return []

    authors = metadata.get("author", [])

    if isinstance(authors, str):
        authors = [authors]

    if not isinstance(authors, list):
        return []

    # Remove empty entries and duplicate names.
    return list(dict.fromkeys(
        author.strip()
        for author in authors
        if isinstance(author, str) and author.strip()
    ))


def format_word_count(count):
    """Format counts with commas and optional decimal places."""

    if isinstance(count, (int, float)):
        if count % 1 == 0:
            return f"{count:,.0f}"

        return f"{count:,.1f}"

    return str(count)


def make_row(label, count, link=None, bold=False):
    """Create a two-column table row."""

    row = nodes.row()

    name = nodes.paragraph()
    value = nodes.paragraph()

    if link:
        name += nodes.reference(
            text=label,
            refuri=link
        )
    elif bold:
        name += nodes.strong(text=label)
    else:
        name += nodes.Text(label)

    value += nodes.Text(
        format_word_count(count)
    )

    for paragraph in (name, value):
        entry = nodes.entry()
        entry += paragraph
        row += entry

    return row


def make_table(first_header, rows):
    """Create a documentation statistics table."""

    table = nodes.table()
    group = nodes.tgroup(cols=2)

    group += nodes.colspec(colwidth=75)
    group += nodes.colspec(colwidth=25)

    header = nodes.thead()
    header += make_row(first_header, "Words")
    group += header

    body = nodes.tbody()

    for label, count, link, bold in rows:
        body += make_row(
            label,
            count,
            link=link,
            bold=bold
        )

    group += body
    table += group

    return table


def render_word_counts(app, doctree, docname):
    """Generate page and author word-count tables."""

    if docname != app.config.root_doc:
        return

    placeholders = [
        node
        for node in doctree.findall(nodes.container)
        if "word-counts-placeholder" in node.get("classes", [])
    ]

    if not placeholders:
        return

    page_rows = []
    author_totals = defaultdict(float)
    overall_total = 0

    for page in sorted(app.env.found_docs):
        page_tree = app.env.get_doctree(page)

        title = next(
            (
                node.astext()
                for node in page_tree.findall(nodes.title)
            ),
            page
        )

        count = count_words(page_tree)
        overall_total += count

        # Add the page to the page statistics table.
        uri = app.builder.get_relative_uri(
            docname, page
        )

        page_rows.append(
            (title, count, uri, False)
        )

        # Read the authors assigned to the page.
        authors = get_page_authors(app, page)

        if not authors:
            authors = ["Unattributed"]

        # Split the page's words equally among authors.
        words_per_author = count / len(authors)

        for author in authors:
            author_totals[author] += words_per_author

    # Add the overall documentation total.
    page_rows.append(
        (
            "Total documentation",
            overall_total,
            None,
            True
        )
    )

    # Generate the author totals.
    author_rows = [
        (author, count, None, False)
        for author, count in sorted(author_totals.items())
    ]

    # Construct both tables.
    result = nodes.container()

    result += nodes.rubric(
        text="Words by Page"
    )

    result += make_table(
        "Documentation Page",
        page_rows
    )

    result += nodes.rubric(
        text="Words by Author"
    )

    result += make_table(
        "Author",
        author_rows
    )

    # Replace the directive with the generated tables.
    for placeholder in placeholders:
        placeholder.replace_self(
            result.deepcopy()
        )


def refresh_index(app, env, added, changed, removed):
    """Rebuild homepage statistics when other pages change."""

    if (added | changed | removed) - {app.config.root_doc}:
        return [app.config.root_doc]

    return []


def setup(app):
    app.add_directive(
        "doc-word-counts",
        WordCounts
    )

    app.connect(
        "doctree-resolved",
        render_word_counts
    )

    app.connect(
        "env-get-outdated",
        refresh_index
    )

    return {
        "parallel_read_safe": True,
        "parallel_write_safe": True,
    }
