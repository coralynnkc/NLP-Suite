#!/usr/bin/env python3
"""Write the documentation site's pages (docs-site/docs/, not kept in git) from their one source each: the TIPS
(`TIPS md/*.md`, also built into the pdfs each GUI's TIPS menu opens) and the wiki (`docs/wiki/*.md`).

    python docs-site/sync.py          # then, in docs-site: npm install, npm run build

Each TIPS file goes in one section, picked by the first rule in SECTIONS its title matches; a title no rule matches
fails the run, so a new TIPS file gets a section on purpose. The wiki's pages go in Getting started and About.
"""

import json
import os
import re
import shutil
import sys
from urllib.parse import unquote

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
TIPS = os.path.join(ROOT, "TIPS md")
WIKI = os.path.join(ROOT, "docs", "wiki")
OUT = os.path.join(HERE, "docs")

# (folder, label, title rules); a title is the TIPS file name without TIPS_NLP_ and .md
SECTIONS = [
    (
        "getting-started",
        "Getting started",
        r"^(Setup |Java |Python |Anaconda|Stanford CoreNLP download|NLP Suite |NLP software options|File handling in|Questions & answers|csv files|Text encoding|Excel Enabling|Acknowledgments)",
    ),
    (
        "ideas",
        "Ideas: things to do with words",
        r"^(Things to do with words|NLP Basic language|Corpus text analysis|The world of emotions|English Language Benchmarks|Find the )",
    ),
    (
        "files",
        "Files and corpora",
        r"^(File|Filename|Date embedded|pdf converters|Newspaper title|Spelling checker|Corpus checker|Data manipulation|Web scraping|Wikipedia|Filtering Function)",
    ),
    (
        "words-and-style",
        "Words and style",
        r"^(Ngram|Stopwords|Style analysis|Sentence|Text readability|Yule|Function Words|Nominalization|Noun analysis|Verb analysis|Clause analysis|Iconic language|Language concreteness|Word similarity|Wordclouds|Multi-Word|Objectivity|Statistical)",
    ),
    (
        "meaning",
        "Topics and meaning",
        r"^(Topic modeling|Word2Vec|BERT (Brief|word)|Semantic similarity|Word Sense|WordNet|Lexical databases|YAGO|W3C|Annotator|Data reduction|Text classifier)",
    ),
    (
        "parsers",
        "Parsers and the CoNLL table",
        r"^(Stanford CoreNLP|DEPREL|POSTAG|Universal dependencies|NLP searches|Coreference|NER|Quote attribution)",
    ),
    ("narrative", "Narrative and networks", r"^(SVO|Character|Shape of stories|Gephi)"),
    ("maps", "Maps", r"^(GIS|QGIS)"),
    ("sentiment", "Sentiment and emotion", r"^(Sentiment analysis|BERT Sentiment|SEANCE)"),
    ("charts", "Charts", r"^(Charts|Excel )"),
    ("pc-ace", "PC-ACE and databases", r"^(PC-ACE|DB SQL|SQL Template)"),
]
WIKI_SECTIONS = {
    "getting-started": [
        "Home",
        "What-the-NLP-Suite-Does",
        "Supported-Systems-Languages",
        "Installation-of-the-NLP-Suite",
        "Install-External-Software",
        "Troubleshooting",
        "Watch-YouTube-Videos",
    ],
    "about": [
        "About",
        "A-Brief-History-of-the-NLP-Suite",
        "The-NLP-Suite-Team",
        "How-to-Cite-the-NLP-Suite",
        "License",
        "NLP-Suite-Architecture",
    ],
}

# the wiki's page names in sentence case, as the Suite's windows write names (docs/copy-style.md)
WIKI_TITLES = {
    "Home": "Welcome",
    "What-the-NLP-Suite-Does": "What the NLP Suite does",
    "Supported-Systems-Languages": "Supported systems & languages",
    "Installation-of-the-NLP-Suite": "Installing the NLP Suite",
    "Install-External-Software": "Installing external software",
    "Watch-YouTube-Videos": "Videos on YouTube",
    "A-Brief-History-of-the-NLP-Suite": "A brief history of the NLP Suite",
    "The-NLP-Suite-Team": "The NLP Suite team",
    "How-to-Cite-the-NLP-Suite": "How to cite the NLP Suite",
    "NLP-Suite-Architecture": "How the NLP Suite is built",
}


def slug(title):
    return re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")


def split_front(md):
    """The TIPS file's own front matter (title: "Stopwords", the title its pdf shows) and the text after it."""
    m = re.match(r"---\n(.*?)\n---\n+", md, re.S)
    if not m:
        return {}, md
    meta = dict(re.findall(r'^(\w+):\s*"?(.*?)"?\s*$', m.group(1), re.M))
    return meta, md[m.end() :]


def first_heading(title, md):
    """The page's title is shown above it: a first heading that says the same goes; one that says more stays, a
    level down."""
    m = re.match(r"# (.+)\n+", md)
    if not m:
        return md
    if m.group(1).strip().lower() == title.lower():
        return md[m.end() :]
    return "## " + md[2:]


def headings_down(md):
    """The TIPS use # for their sections; on the site the page title is the only top-level heading (Docusaurus
    drops the title of a page with a # heading of its own), so each heading goes one level down, outside code."""
    if not re.search(r"^# ", md, re.M):
        return md
    out, fence = [], False
    for line in md.split("\n"):
        if line.lstrip().startswith(("```", "~~~")):
            fence = not fence
        elif not fence and re.match(r"#{1,5} ", line):
            line = "#" + line
        out.append(line)
    return "\n".join(out)


def wiki_link(m, where):
    """A link to a wiki page by name (Installation-of-the-NLP-Suite#a-part) goes to the page's file."""
    if m.group(1) not in where:
        return m.group(0)
    folder, page = where[m.group(1)]
    return f"](../{folder}/{page}.md{m.group(2) or ''})"


def front(title, position, extra=""):
    return f"---\ntitle: {json.dumps(title)}\nsidebar_position: {position}\n{extra}---\n\n"


def main():
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    labels = dict((f, label) for f, label, _ in SECTIONS)
    labels["about"] = "About"
    order = [f for f, _, _ in SECTIONS] + ["about"]
    for i, folder in enumerate(order):
        os.makedirs(os.path.join(OUT, folder))
        with open(os.path.join(OUT, folder, "_category_.json"), "w") as f:
            json.dump({"label": labels[folder], "position": i + 1, "collapsed": folder != "getting-started"}, f)

    # the wiki: its links are page names (Installation-of-the-NLP-Suite); they become links to the page's file
    where = {name: (folder, slug(name.replace("-", " "))) for folder, names in WIKI_SECTIONS.items() for name in names}
    missing = sorted(set(f[:-3] for f in os.listdir(WIKI) if f.endswith(".md") and not f.startswith("_")) - set(where))
    if missing:
        sys.exit("wiki pages with no section in WIKI_SECTIONS: " + ", ".join(missing))
    for name, (folder, s) in where.items():
        md = open(os.path.join(WIKI, name + ".md"), encoding="utf-8").read()
        md = re.sub(
            r"\]\(([A-Z][\w-]*)(#[\w-]+)?\)",
            lambda m: wiki_link(m, where),
            md,
        )
        title = WIKI_TITLES.get(name, name.replace("-", " "))
        md = headings_down(first_heading(title, md))
        pos = WIKI_SECTIONS[folder].index(name) + 1
        with open(os.path.join(OUT, folder, s + ".md"), "w", encoding="utf-8") as f:
            f.write(front(title, pos, "slug: /\n" if name == "Home" else "") + md)

    # the TIPS, after the wiki's pages in Getting started, alphabetical in each section
    unplaced, placed = [], {}
    for name in sorted(f[:-3] for f in os.listdir(TIPS) if f.endswith(".md")):
        short = re.sub(r"^TIPS_NLP_", "", name)
        folder = next((f for f, _, rule in SECTIONS if re.search(rule, short)), None)
        if folder is None:
            unplaced.append(name)
        else:
            placed[name] = (folder, slug(short.replace("_", ": ")))

    def tips_link(m):
        # a link to another TIPS pdf (TIPS_NLP_Statistical%20measures.pdf) goes to its page
        target = placed.get(unquote(m.group(1)))
        return f"](../{target[0]}/{target[1]}.md)" if target else m.group(0)

    pages = []
    for name, (folder, s) in placed.items():
        md = open(os.path.join(TIPS, name + ".md"), encoding="utf-8").read()
        for d in set(re.findall(r"\]\(media/([^/)]+)/", md)):
            shutil.copytree(os.path.join(TIPS, "media", d), os.path.join(OUT, folder, "media", d), dirs_exist_ok=True)
        md = re.sub(r"\]\(<(?:\.\./TIPS/)?(TIPS_NLP_[^>]+?)\.pdf>\)", tips_link, md)
        md = re.sub(r"\]\((?:\.\./TIPS/)?(TIPS_NLP_[^)\s]+?)\.pdf\)", tips_link, md)
        meta, md = split_front(md)
        page_title = meta.get("title") or re.sub(r"^TIPS_NLP_", "", name).replace("_", ": ")
        pages.append((folder, page_title.lower(), page_title, s, headings_down(first_heading(page_title, md))))
    counts = {}
    for folder, _, page_title, s, md in sorted(pages):  # by title in each section
        counts[folder] = counts.get(folder, 0) + 1
        with open(os.path.join(OUT, folder, s + ".md"), "w", encoding="utf-8") as f:
            f.write(front(page_title, 100 + counts[folder]) + md)
    if unplaced:
        sys.exit("TIPS with no section (add a rule to SECTIONS): " + ", ".join(unplaced))
    summary = ", ".join(f"{folder} {n}" for folder, n in counts.items())
    sys.stdout.write(f"{sum(counts.values())} TIPS and {len(where)} wiki pages: {summary}\n")


if __name__ == "__main__":
    main()
