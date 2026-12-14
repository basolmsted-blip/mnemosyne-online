"""Shared renderers for Mnemosyne's manifest-driven static publications."""

import json
from html import escape
import re


def menu_button():
    return ('<button class="menu-toggle" type="button" aria-expanded="false" '
            'aria-controls="mobile-navigation">MENU <span class="hamburger" '
            'aria-hidden="true"><i></i><i></i><i></i></span></button>')


def header_bar(prefix, back_target='index.html'):
    return f"""<div class="article-bar">
      <a class="back" href="{prefix}{back_target}" aria-label="Back"><span class="back-chevron" aria-hidden="true"></span></a>
      <a class="brand" href="{prefix}index.html"><img alt="Mnemosyne home" src="{prefix}assets/publishing/wordmark.png"></a>
      {menu_button()}
    </div>
    <div class="gallery-header institutional-mobile">
      <a class="gallery-logo" href="{prefix}index.html" aria-label="Mnemosyne home"><img src="{prefix}assets/images/homepage/mnemosyne-logo-dark.webp" width="1491" height="1241" alt=""></a>
      {menu_button()}
    </div>"""


def navigation_links(destinations, prefix):
    links = []
    for destination in destinations:
        label = escape(destination['label'])
        if destination['ready'] and destination['href']:
            links.append(f'<a href="{prefix}{escape(destination["href"].lstrip("/"))}index.html">{label}</a>')
        else:
            links.append(f'<button type="button" aria-disabled="true" title="Coming soon">{label}</button>')
    return ''.join(links)


def shell(title, body, prefix, homepage, destinations, *, article=None, discovery=False, home_back=False):
    nav = navigation_links(destinations, prefix)
    assets = prefix + 'assets/publishing/'
    back_target = 'articles/index.html' if article and not home_back else 'index.html'
    bar = header_bar(prefix, back_target)
    kind = 'article-page' if article else 'listing-page'
    accent = article['accent'] if article else '#444039'
    description = f'<meta name="description" content="{escape(article["description"])}">' if article else ''
    panel = f'<div class="mobile-menu" id="mobile-navigation" inert><nav aria-label="Site navigation" data-navigation>{nav}</nav></div>'
    banner_styles = (
        f'<link rel="stylesheet" href="{assets}catalogue.css?v=13">'
        if discovery or (article and article.get('related')) else ''
    )
    discovery_style = f'<link rel="stylesheet" href="{assets}articles.css?v=latest20">' if discovery and title == 'Articles' else ''
    discovery_script = f'<script defer src="{assets}publication-search.js?v=2"></script><script defer src="{assets}catalogue.js?v=9"></script>' if discovery else ''
    return f'''<!doctype html>
<html lang="en-US"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{escape(title)} | Mnemosyne</title>{description}
<link rel="stylesheet" href="{prefix}assets/css/homepage.css">
<link rel="stylesheet" href="{assets}publishing.css?v=8">{banner_styles}{discovery_style}

<script defer src="{assets}publishing.js?v=7"></script>{discovery_script}<link rel="icon" href="{prefix}favicon.svg?v=2" type="image/svg+xml" sizes="any">
<link rel="icon" href="{prefix}favicon-dark.svg" type="image/svg+xml" sizes="any" media="(prefers-color-scheme: dark)"><link rel="stylesheet" href="{prefix}assets/css/interface.css?v=6"><script defer src="{prefix}assets/css/site-navigation.js?v=2"></script></head>
<body class="{kind}" style="--accent:{escape(accent)}"><header class="mast">{bar}
{panel}</header>
<main>{body}</main></body></html>
'''


def publication_classification(meta):
    label = meta.get('discipline') if meta['type'].lower() == 'chat' else None
    return f'<span class="classification">{escape(label or meta["type"])}</span>'


def publication_index_attributes(meta):
    words = ' '.join([meta.get(key, '') for key in (
        'title', 'subtitle', 'description', 'author', 'type', 'discipline')] + meta.get('tags', []))
    topics = json.dumps(meta.get('discovery_topics', meta.get('tags', [])))
    return (f' data-topics="{escape(topics)}" data-publication-type="{escape(meta["type"].casefold())}"'
            f' data-catalogue-keywords="{escape(words)}"')


def banner(meta, kind, prefix, *, heading='h2', indexed=False, show_chevron=False):
    base = prefix + meta['path']
    url = escape(base + 'index.html')
    thumbnail = escape(base + meta['thumbnail'])
    dimensions = ''
    if meta.get('thumbnail_width') and meta.get('thumbnail_height'):
        dimensions = f' width="{int(meta["thumbnail_width"])}" height="{int(meta["thumbnail_height"])}"'
    title = escape(meta['title'])
    subtitle = f'<p class="publication-subtitle">{escape(meta["subtitle"])}</p>' if meta.get('subtitle') else ''
    institution = ''
    if meta.get('institution'):
        logo = f'<img src="{escape(base + meta["institution_logo"])}" alt="">' if meta.get('institution_logo') else ''
        institution = f'<span class="publication-institution">{logo}{escape(meta["institution"])}</span>'
    search = publication_index_attributes(meta) if indexed else ""
    details = ''
    if indexed and meta.get('description') and meta['id'] != 'ESS002NOV2026':
        details = f'<p class="publication-description">{escape(meta["description"])}</p>'
    chevron = ''
    if kind != 'C' or show_chevron:
        chevron = '<svg class="publication-chevron" viewBox="0 0 16 24" aria-hidden="true"><path d="m4 3 8 9-8 9"/></svg>'
    return f'''<article class="publication-banner publication-banner--{kind}" style="--accent:{escape(meta["accent"])}"{search}>
<a class="publication-link" draggable="false" href="{url}">
  <span class="publication-art"><img draggable="false" src="{thumbnail}" alt=""{dimensions}></span>
  <div class="publication-copy">
    {publication_classification(meta)}
    <{heading} class="publication-title">{title}</{heading}>
    {subtitle}<p class="publication-byline"><strong>{escape(meta["author"])}</strong>
      <span aria-hidden="true">·</span><span>{escape(meta["date"])}</span></p>
    {institution}{details}
  </div>{chevron}
</a></article>'''


def catalogue(manifests):
    from datetime import datetime, timezone
    from pathlib import PurePosixPath

    now = datetime.now(timezone.utc)
    manifests = [
        meta for meta in manifests
        if meta.get('path') and not PurePosixPath(meta['path']).is_absolute()
        and '..' not in PurePosixPath(meta['path']).parts
        and meta.get('status', 'published') in ('public', 'published')
        and not meta.get('draft') and meta.get('published', True)
        and (not meta.get('published_at') or
             datetime.fromisoformat(meta['published_at'].replace('Z', '+00:00')) <= now)
    ]
    accents = {'Article': '#592727', 'Investigation': '#4d6393', 'Quick Read': '#719d73'}
    manifests = [dict(meta, accent=accents.get(meta['type'], meta['accent'])) for meta in manifests]
    cards = ''.join(banner(meta, 'A', '../', heading='h3', indexed=True) for meta in manifests)
    lead = next((meta for meta in manifests if meta['type'] == 'Investigation'), None)
    latest_items = ([lead] + [meta for meta in manifests if meta is not lead] if lead else manifests)[:4]
    def latest_card(meta):
        return f'<li>{banner(meta, "C", "../", heading="h3", show_chevron=True)}</li>'

    secondary = latest_items[1:] if lead else latest_items
    slides = ''.join(latest_card(meta) for meta in secondary)
    if lead:
        if slides:
            slides = (f'<li class="latest-secondary"><ul class="latest-secondary-track" '
                      f'aria-label="More latest publications">{slides}</ul></li>')
        slides = latest_card(lead) + slides
    dots = ''.join(
        f'<li><button type="button" aria-label="{escape(meta["title"])}"'
        f'{" aria-current=true" if index == 0 else ""}></button></li>'
        for index, meta in enumerate(secondary)) if len(secondary) > 1 else ''
    pagination = ''
    if dots:
        def step(direction, label, path, disabled=''):
            return (f'<button type="button" class="latest-step" data-step="{direction}" '
                    f'aria-label="{label}"{disabled}><svg viewBox="0 0 16 16" '
                    f'aria-hidden="true"><path d="{path}"/></svg></button>')
        previous = step('-1', 'Previous article', 'm10 3-5 5 5 5', ' disabled')
        following = step('1', 'Next article', 'm6 3 5 5-5 5')
        pagination = (f'<div class="latest-controls" role="group" aria-label="Browse latest articles" hidden>'
                      f'{previous}<ol class="latest-pagination" aria-label="Choose a publication">'
                      f'{dots}</ol>{following}</div>')
    empty = '<p>No published articles yet.</p>' if not manifests else ''
    latest = f'''<section id="latest" aria-labelledby="latest-heading">
    <h2 id="latest-heading" class="catalogue-section-heading">Latest</h2>
    <ol class="latest-track" data-lead-investigation="{str(bool(lead)).lower()}" data-count="{min(4, len(manifests))}">{slides}</ol>
    {pagination}</section>''' if slides else ''
    return f'''<div class="catalog catalogue journal" data-catalogue>
    <header class="journal-heading"><h1>Articles</h1></header>
    {latest}
    <section id="all-articles" aria-labelledby="catalogue-heading">
      <h2 id="catalogue-heading" class="catalogue-section-heading">All Publications</h2>
      <form class="journal-tools" role="search">
        <label>Search publications<input data-catalogue-search type="search" placeholder="Title, subject, or author"></label>
        <label>Filter by<select data-filter>
          <option value="">All publications</option><option value="investigation">Investigations</option>
          <option value="article">Articles</option><option value="quick read">Quick Reads</option><option value="chat">Chats</option>
        </select></label>
        <label>Sort by<select data-sort><option value="latest">Latest</option><option value="oldest">Oldest</option></select></label>
      </form>
      <p class="catalogue-empty" role="status"></p>
      <div class="catalogue-rows">{cards}</div>{empty}
      <button type="button" data-clear hidden>Clear search</button>
    </section></div>'''


def entrance(meta):
    icon = '<svg viewBox="0 0 18 18" aria-hidden="true" focusable="false"><path d="{path}"/></svg>'
    minus = icon.format(path='M4.5 9h9')
    plus = icon.format(path='M4.5 9h9 M9 4.5v9')
    controls = f'''<div class="reader" role="group" aria-label="Reading size">
<button type="button" data-size="standard" aria-label="Standard text size, 12 points" disabled>{minus}</button>
<span>Aa</span>
<button type="button" data-size="large" aria-label="Enlarged text size, 14 points">{plus}</button></div>'''
    hero = ''
    if meta.get('hero'):
        view = ''.join(f'--hero-{k}:{escape(str(v))};' for k, v in meta.get('hero_view', {}).items())
        hero = f'<div class="hero" style="{view}"><img src="{escape(meta["hero"])}" alt="{escape(meta.get("hero_alt", ""))}"></div>'
    subtitle = f'<i>{escape(meta["subtitle"])}</i>' if meta.get('subtitle') else ''
    advisories = ''.join(f'<li>{escape(advisory)}</li>' for advisory in meta.get('advisories', []))
    if advisories:
        advisories = f'<ul class="advisories" aria-label="Content advisories">{advisories}</ul>'
    title = escape(meta["title"])
    if meta.get("title_first_line"):
        first = escape(meta["title_first_line"])
        title = f'<span class="title-first-line">{first}</span>' + title.removeprefix(first)
    title_style = ''
    if meta.get("title_acute_i"):
        accent = '<span class="sunday-acute-i" aria-hidden="true"></span>'
        title = re.sub(r'\S*í\S*', lambda word: (
            '<span style="white-space:nowrap">' + word[0].replace('í', accent) + '</span>'
        ), title)
        title_style = ' style="overflow-wrap:normal"'
    return f'''{controls}<header class="entrance">{hero}{publication_classification(meta)}
<h1 aria-label="{escape(meta['title'])}"{title_style}>{title}</h1>{subtitle}<strong>{escape(meta["author"])}</strong>
<time>{escape(meta["date"])}</time>{advisories}</header>'''


def figure(data):
    number = escape(data['number'])
    variants = data.get('variants', [])
    choices = ''.join(
        f'<button type="button" data-map="{escape(v["key"])}" aria-pressed="{str(v["image"] == data["image"]).lower()}" '
        f'data-image="{escape(v["image"])}" data-full-image="{escape(v.get("full_image", v["image"]))}" '
        f'data-alt="{escape(v["alt"])}">{escape(v["label"])}</button>' for v in variants)
    if choices:
        choices = f'<div class="choices" role="group" aria-label="Coastline date">{choices}</div>'
    credit = f'<p class="credit">{data["visible_credit"]}</p>' if data.get('visible_credit') else ''
    source = f'<div class="source">{data["source"]}</div>' if data.get('source') else ''
    register_button = (f'<button type="button" data-register="sources-{number}">Figure references</button>'
                       if data.get('references') else '')
    return f'''<figure id="figure-{number}" class="{escape(data["format"])}">{choices}
<a class="enlarge" href="{escape(data.get("full_image", data["image"]))}" aria-label="Enlarge Figure {number}"><img loading="lazy" src="{escape(data["image"])}" alt="{escape(data["alt"])}"></a>
<figcaption>{credit}<details><summary><b>Figure {number}</b><span>Caption &amp; sources <i class="caption-chevron" aria-hidden="true"></i></span></summary>
<div class="info"><p>{data["caption"]}</p>{source}{register_button}</div></details></figcaption></figure>'''


def register(number, records):
    items = []
    for record in records:
        links = ' '.join(f'<a href="{escape(url)}">Original publication</a>' for url in record.get('urls', []))
        items.append(f'<li><b>[{escape(record["id"])}]</b> <strong>{escape(record["heading"])}</strong>'
                     f'<p>{record["citation"]}</p><small>{record["use"]}</small>{links}</li>')
    number = escape(number)
    return (f'<dialog class="register" id="sources-{number}" aria-labelledby="ref-{number}">'
            f'<button type="button" class="close" aria-label="Close references" autofocus>×</button>'
            f'<header>Figure {number}<h2 id="ref-{number}">References</h2></header><ul>{"".join(items)}</ul></dialog>')


EXTERNAL_ICON = ('<svg viewBox="0 0 16 16" aria-hidden="true" focusable="false">'
                 '<path d="M9 2.5h4.5V7m0-4.5-6 6m-1-4.5h-4v9.5h9.5v-4"/></svg>')


def original_publication(url):
    return f'<a class="scholarly-link" href="{escape(url)}">Original publication {EXTERNAL_ICON}</a>'


def closing_section(heading, content, css_class):
    return f'<section id="{css_class}" class="closing-section {css_class}"><h2>{heading}</h2>{content}</section>'


def further_reading(readings):
    entries = []
    for reading in readings:
        author = ' · '.join(escape(reading[key]) for key in ('author', 'year') if reading.get(key))
        link = original_publication(reading['url']) if reading.get('url') else ''
        title = escape(reading['title'])
        if reading.get('title_italic'):
            title = f'<em>{title}</em>'
        entries.append(f'''<li><h3>{title}</h3>
<p class="reading-author">{author}</p><p class="reading-type">{escape(reading.get("type", ""))}</p>
<p class="reading-recommendation">{reading["description"]}</p>{link}</li>''')
    return closing_section('Further Reading', f'<ul>{"".join(entries)}</ul>', 'further-reading')


def references(notes):
    entries = []
    for note in notes:
        number = note['number']
        citation, urls = [], []
        remaining = note['citation']
        # The input carries approved hyperlinks as markup. All text and punctuation
        # are preserved in the copyable citation and its original URLs stay intact.
        for match in re.finditer(r'<a\b[^>]*href="(https?://[^"]+)"[^>]*>.*?</a>', remaining, re.S):
            urls.append(match[1])
            citation.append(match.span())
        visible = remaining
        for start, end in reversed(citation):
            # Suppress the comma separating a displayed raw URL and collapse its
            # final period into the preceding bibliographic sentence.
            begin = start - 2 if visible[start-2:start] == ', ' else start
            visible = visible[:begin] + visible[end:]
        links = ' '.join(original_publication(url.replace('&amp;', '&')) for url in urls)
        ret = (f'<a class="return-to-text" href="#{escape(note["returns"][0])}" data-return="{number}">Return to text</a>'
               if note.get('returns') else '')
        extra = f'<p class="reference-note">{note["note"]}</p>' if note.get('note') else ''
        full_citations = note.get('full_citations')
        if not full_citations and note.get('full_citation'):
            full_citations = [note['full_citation']]
        copy = ''
        if full_citations:
            label = 'Full citation' if len(full_citations) == 1 else 'Full citations'
            entries_html = ''.join(f'<p>{entry}</p>' for entry in full_citations)
            copy = f'<details class="full-citation"><summary>{label}</summary>{entries_html}</details>'
        actions = f'<div class="reference-actions">{links}{copy}{ret}</div>' if links or ret else ''
        entries.append(f'''<li id="note-{number}" tabindex="-1"><span class="reference-number" aria-hidden="true">{number}</span>
<div class="reference-content"><div class="reference-citation">{visible.strip()}</div>{extra}{actions}</div></li>''')
    return f'<details id="article-references" class="closing-section article-references"><summary><h2>References</h2></summary><ol role="list">{"".join(entries)}</ol></details>'


def publication(meta, by_id, prefix):
    blocks, registers = [], []
    has_figures = False
    for block in meta['manuscript']:
        if block.get('movement'):
            blocks.append('<hr>')
        elif 'figure' in block:
            data = block['figure']
            has_figures = True
            blocks.append(figure(data))
            if data.get('references'):
                registers.append(register(data['number'], data['references']))
        else:
            blocks.append(block['html'])
    closing = []
    if meta.get('acknowledgments'):
        closing.append(closing_section('Acknowledgments', f'<p>{meta["acknowledgments"]}</p>', 'acknowledgments'))
    if meta.get('recommendations'):
        closing.append(further_reading(meta['recommendations']))
    if meta.get('references'):
        closing.append(references(meta['references']))
    if meta.get('related'):
        cards = ''.join(banner(by_id[key], 'A', prefix, heading='h3') for key in meta['related'])
        closing.append(closing_section('Continue Exploring', cards, 'continue-exploring'))
    if meta.get('articles_link'):
        closing.append(f'<a class="article-index-link" href="{prefix}articles/index.html">Continue exploring articles</a>')
    closing_style = ' article-closing--section-rules' if meta.get('closing_section_rules') else ''
    footer = f'<footer class="article-closing{closing_style}">{"".join(closing)}</footer>' if closing else ''
    viewer = figure_viewer() if has_figures else ''
    return f'{entrance(meta)}<article class="manuscript">{"".join(blocks)}</article>{footer}{viewer}{"".join(registers)}'


def figure_viewer():
    """Shared figure examination markup, independent of the article."""
    return """<dialog id="viewer" aria-labelledby="viewer-title">
      <p id="viewer-title">Figure</p>
      <button class="viewer-close" type="button" aria-label="Close figure" title="Close figure (Esc)" autofocus><span class="viewer-icon icon-close" aria-hidden="true"></span></button>
      <div class="viewer-stage">
        <div class="canvas"><img alt=""></div>
        <div class="toolbar" role="group" aria-label="Figure controls">
          <button type="button" data-zoom="-1" aria-label="Zoom out" title="Zoom out (−)"><span class="viewer-icon icon-minus" aria-hidden="true"></span></button>
          <output aria-label="Magnification">100%</output>
          <button type="button" data-zoom="1" aria-label="Zoom in" title="Zoom in (+)"><span class="viewer-icon icon-plus" aria-hidden="true"></span></button>
          <span class="viewer-separator" aria-hidden="true"></span>
          <button type="button" data-fit aria-label="Fit to screen" title="Fit to screen"><span class="viewer-icon icon-fit" aria-hidden="true"></span></button>
          <button type="button" data-info aria-label="Figure information" title="Figure information" aria-controls="viewer-information" aria-expanded="false"><span class="viewer-icon icon-info" aria-hidden="true">i</span></button>
        </div>
        <aside class="viewer-info" id="viewer-information" aria-label="Caption and sources" hidden></aside>
      </div>
    </dialog>"""

