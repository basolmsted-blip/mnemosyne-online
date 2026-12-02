"""Static publishing components. Generate from approved content before deployment."""
from html import escape
import re

def source_records(raw):
    # A source starts only with a bracketed source ID following a list number.
    pattern = r'(?m)^\s*\d+\.[\s\u200b]*\[([A-Z0-9]+)\]\s*'
    pieces = re.split(pattern, raw)
    records = []
    for ident, content in zip(pieces[1::2], pieces[2::2]):
        heading, rest = content.strip().split(' — ', 1)
        # Manifest extraction preserves the author's line-ending zero-width separator.
        use, citation = re.split(r'\u200b\s*\n', rest, maxsplit=1)
        citation = ' '.join(citation.split()).replace('\u200b','')
        urls = re.findall(r'https?://\S+',citation)
        records.append((ident,heading,' '.join(use.split()),citation,urls))
    assert len(records) == len(set(r[0] for r in records)) and records
    return records

def register(number,records):
    items=[]
    for ident,author,use,citation,urls in records:
        for url in urls: citation=citation.replace(url,'').strip()
        links=' '.join(f'<a href="{escape(u.rstrip("."))}">Original publication</a>' for u in urls)
        items.append(f'<li><b>[{ident}]</b> <strong>{escape(author)}</strong><p>{escape(citation)}</p><small>{escape(use)}</small>{links}</li>')
    return f'<dialog class="register" id="sources-{number}" aria-labelledby="ref-{number}"><button class="close" aria-label="Close references">×</button><header>Figure {number}<h2 id="ref-{number}">References</h2></header><ul>{"".join(items)}</ul></dialog>'

def banner(meta,kind,prefix):
    url=prefix+meta['path']
    search=escape(' '.join([meta[k] for k in ('title','subtitle','description','author','type')]+meta['tags']),quote=True)
    return f'''<article class="banner type-{kind}" style="--accent:{meta['accent']}" data-search="{search}"><img src="{url}thumbnail.jpg" alt=""><div><span class="classification">{meta['type']}</span><h2><a href="{url}index.html">{escape(meta['title'])}</a></h2><i>{escape(meta['subtitle'])}</i><p>{escape(meta['description'])}</p><small><strong>{meta['author']}</strong> · {meta['date']}</small></div></article>'''

def shell(title, body, prefix, accent, *, article=False):
    destinations = [('Home', ''), ('Monthly Collections', 'monthly-collections/'),
                    ('Kids', 'kids/'), ('Articles', 'articles/'),
                    ('Chats', 'chats/'), ('About', 'about/')]
    if article:
        destinations.append(('Explore', 'explore/'))
    nav = ''.join(f'<a href="{prefix}{path}index.html">{name}</a>' for name, path in destinations)
    assets = prefix + 'assets/publishing/'
    homepage = prefix + 'assets/images/homepage/'
    menu_button = """<button class="menu-toggle" type="button" aria-expanded="false" aria-controls="mobile-navigation">MENU <span class="hamburger" aria-hidden="true"><i></i><i></i><i></i></span></button>"""
    if article:
        bar = f"""<div class="article-bar">
          <a class="back" href="{prefix}articles/index.html"><span aria-hidden="true">←</span> Back</a>
          <a class="brand" href="{prefix}index.html"><img alt="Mnemosyne" src="{assets}logo.png"></a>
          {menu_button}
        </div>"""
    else:
        bar = f"""<div class="gallery-header">
          <a class="gallery-logo" href="{prefix}index.html" aria-label="Mnemosyne home"><img src="{homepage}mnemosyne-logo-dark.webp" width="1491" height="1241" alt=""></a>
          <nav class="desktop-nav" aria-label="Main navigation" data-navigation>{nav}</nav>
          <button class="sound-toggle" type="button" aria-pressed="false" data-track="{prefix}assets/audio/homepage-ambience.wav"><img class="sound-zigzag" src="{homepage}page-element-sound.webp" alt=""><span>Sound Off</span></button>
          {menu_button}
        </div>"""
    kind = 'article-page' if article else 'listing-page'
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{escape(title)} | Mnemosyne</title>
    <link rel="stylesheet" href="{prefix}assets/css/homepage.css"><link rel="stylesheet" href="{assets}publishing.css">
    <script defer src="{prefix}assets/js/ambience.js"></script><script defer src="{assets}publishing.js"></script></head>
    <body class="{kind}" style="--accent:{accent}"><header class="mast">{bar}
      <div class="mobile-menu" id="mobile-navigation" inert><nav aria-label="Mobile navigation" data-navigation>{nav}</nav></div>
    </header><main>{body}</main></body></html>"""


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
