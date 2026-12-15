"""Render the curated discovery page from published manifests in release order."""
import json
import re
from html import escape as h
from pathlib import Path
from random import Random
from components import banner, publication_index_attributes, shell
ROOT = Path(__file__).resolve().parent.parent

def featured(m, index):
    photo=m['showcase']
    path='../'+m['path']
    images={k:h(path+v) for k,v in photo['images'].items()}
    density_source = photo.get('mobile_high_density')
    density_srcset = f''' srcset="{images['mobile']} 834w, {h(path+density_source)} 1585w" sizes="100vw"''' if density_source else ''
    return f'''<section class="feature" aria-label="{h(m['title'])}" {('hidden inert' if index else '')}>
<picture><source media="(min-width:1200px)" srcset="{images['desktop']}"><source media="(min-width:700px)" srcset="{images['narrow']}"><img src="{images['mobile']}"{density_srcset} alt="{h(photo['alt'])}" {'loading="lazy"' if index else 'fetchpriority="high"'}></picture>
<div class="feature-copy"><span>Investigation</span><h2>{h(m['title'])}</h2><em>{h(m['subtitle'])}</em><p>{h(m['description'])}</p><a href="{h(path)}index.html">Read the investigation <span class="inline-arrow" aria-hidden="true">→</span></a></div>
<button type="button" class="info-button" aria-label="Photograph information" aria-haspopup="dialog" aria-controls="caption-{index}"><span aria-hidden="true">i</span></button>
<dialog class="photo-caption" id="caption-{index}" aria-label="Photograph information"><button type="button" class="caption-close" aria-label="Close photograph information" autofocus>×</button><p class="caption-text">{h(photo['caption'])}</p><div class="photo-sources"><p class="source">Source: {h(photo['source'])} <a href="{h(photo['url'])}">Original publication</a></p><p class="source">{h(photo['rights'])}</p><p class="source">{h(photo.get('composition_note', ''))}</p></div></dialog>
</section>'''

def question(m):
    q=m['question'];base='../'+m['path']
    return f'''<article class="question" style="--accent:{h(m['accent'])}"><img draggable="false" loading="eager" src="{h(base+m['thumbnail'])}" alt=""><div><h2>{h(q['title'])}</h2><p>{h(q['subtitle'])}</p><a href="{h(base)}index.html" draggable="false">Read <em>{h(m['title'])}</em> <svg class="question-arrow" viewBox="0 0 22 12" aria-hidden="true"><path d="M1 6h18m-5-4 5 4-5 4"/></svg></a></div></article>'''

def question_selection(history):
    """Choose the newest, a returning banner, and the previous newest."""
    if len(history) < 3:
        return history[::-1]
    middle = None
    for index in range(2, len(history)):
        candidates = [banner for banner in history[:index - 1] if banner['id'] != middle]
        # Seed each draw from the addition so rebuilds and visits keep the same selection.
        chosen = Random(history[index]['id']).choice(candidates)
        middle = chosen['id']
    return [history[-1], chosen, history[-2]]


def discovery_card(meta, *, result=False):
    attributes = publication_index_attributes(meta) if result else ''
    desktop = banner(meta, 'A', '../', heading='h3')
    mobile = banner(meta, 'C', '../', heading='h3', show_chevron=True)
    return (f'<div class="discovery-card"{attributes}>'
            f'<div class="desktop-card">{desktop}</div>'
            f'<div class="mobile-card">{mobile}</div></div>')



def latest_publications(manifests):
    latest = [meta for meta in manifests if meta.get('thumbnail')][:3]
    if not latest:
        return ''
    cards = []
    for meta in latest:
        url = '../' + meta['path'] + 'index.html'
        image = '../' + meta['path'] + meta['thumbnail']
        dimensions = ''
        if meta.get('thumbnail_width') and meta.get('thumbnail_height'):
            dimensions = f' width="{int(meta["thumbnail_width"])}" height="{int(meta["thumbnail_height"])}"'
        subtitle = (
            f'<p class="explore-latest-subtitle">{h(meta["subtitle"])}</p>'
            if meta.get('subtitle') else ''
        )
        cards.append(f"""<li><a class="explore-latest-card" href="{h(url)}" style="--accent:{h(meta['accent'])}">
  <img class="explore-latest-art" src="{h(image)}" alt=""{dimensions} loading="lazy" decoding="async" draggable="false">
  <div class="explore-latest-copy">
    <span class="explore-latest-type">{h(meta['type'])}</span>
    <h3>{h(meta['title'])}</h3>
    {subtitle}
    <p class="explore-latest-byline"><strong>{h(meta['author'])}</strong><span aria-hidden="true"> · </span>{h(meta['date'])}</p>
    <p class="explore-latest-description">{h(meta['description'])}</p>
  </div>
</a></li>""")
    controls = ''
    if len(cards) > 1:
        dots = ''.join(
            f'<li><button type="button" data-latest-slide="{i}" aria-label="{h(meta["title"])}"></button></li>'
            for i, meta in enumerate(latest)
        )
        controls = f"""<div class="latest-controls explore-latest-controls" role="group" aria-label="Browse latest publications" hidden>
  <button type="button" class="latest-step" data-step="-1" aria-label="Previous publication" disabled><svg viewBox="0 0 16 16" aria-hidden="true"><path d="m10 3-5 5 5 5"/></svg></button>
  <ol class="latest-pagination" aria-label="Choose a publication">{dots}</ol>
  <button type="button" class="latest-step" data-step="1" aria-label="Next publication"><svg viewBox="0 0 16 16" aria-hidden="true"><path d="m6 3 5 5-5 5"/></svg></button>
</div>"""
    return f"""<section class="explore-latest" aria-labelledby="explore-latest-heading">
  <h2 id="explore-latest-heading">Latest</h2>
  <ul class="explore-latest-track" aria-label="Latest publications">{''.join(cards)}</ul>
  {controls}
  <a class="explore-latest-all" href="../articles/index.html"><span class="explore-latest-label-wide">Check out all recent publications and more</span><span class="explore-latest-label-mobile">See all latest publications</span> <span class="inline-arrow" aria-hidden="true">→</span></a>
</section>"""


def refresh_home_explore(latest, questions, stylesheet, script):
    """Refresh the shared Explore sections without rebuilding the landing page."""
    path = ROOT / 'index.html'
    page = path.read_text(encoding='utf-8')
    heading = '<h1 class="explore-title">EXPLORE</h1>'
    start = page.index(heading) + len(heading)
    question_start = page.index('<div class="questions">', start)
    question_end = page.index('<section class="discovery-search">', question_start)
    shared = (latest + questions).replace('"../articles/', '"articles/')
    page = page[:start] + shared + page[question_end:]
    for asset in (stylesheet, script):
        filename = asset.split('?')[0]
        pattern = rf'"explore/{re.escape(filename)}(?:\?[^"]*)?"'
        page = re.sub(pattern, f'"explore/{asset}"', page)
    page = re.sub(r'"assets/publishing/catalogue\.css\?[^"]+"', '"assets/publishing/catalogue.css?v=14"', page)
    path.write_text(page, encoding='utf-8')


def build(manifests, homepage, destinations):
    config=json.loads((ROOT/'publishing/discovery.json').read_text())
    def select(key,kind=None,limit=None):
        ids=config[key];result=[m for m in manifests if m['id'] in ids and (not kind or m['type']==kind)]
        if len(result)!=len(ids) or limit and len(result)>limit:raise ValueError('Invalid discovery selection: '+key)
        by_id = {m['id']:m for m in result}
        return [by_id[id] for id in ids]
    features=select('featuredInvestigations','Investigation',3)
    features=[dict(meta,showcase=dict(meta['showcase'],mobile_high_density=config.get('featuredMedia',{}).get(meta['id']))) for meta in features]
    questions=question_selection(select('questionBanners'))
    quick=select('quickReads','Quick Read')
    content=''
    if features:
        controls=''
        if len(features)>1:
            bars=''.join(f'<button class="progress" aria-label="Show investigation {i+1}"><i></i></button>' for i in range(len(features)))
            controls=f'<div class="slide-controls"><button data-step="-1" aria-label="Previous investigation"><span class="inline-arrow" aria-hidden="true">‹</span></button>{bars}<button data-step="1" aria-label="Next investigation"><span class="inline-arrow" aria-hidden="true">›</span></button><button data-pause>Pause</button></div>'
        credits=''.join(f'<span {("hidden" if i else "")}>{h(m["showcase"]["credit"])}</span>' for i,m in enumerate(features))
        content='<div class="showcase">'+''.join(featured(m,i) for i,m in enumerate(features))+controls+'</div><aside class="attribution">'+credits+'</aside>'
    latest_markup = latest_publications(manifests)
    questions_markup = '<div class="questions">' + ''.join(map(question, questions)) + '</div>'
    content += '<h1 class="explore-title">EXPLORE</h1>' + latest_markup + questions_markup
    rows = [discovery_card(meta, result=True) for meta in manifests]
    available={t.casefold() for m in manifests for t in m.get('discovery_topics', m.get('tags', []))}
    topic_buttons=''.join(f'<button type="button" data-topic="{h(t)}" aria-pressed="false">{h(t)}</button>' for t in sorted(config['suggestedTopics'], key=str.casefold) if t.casefold() in available)
    content+='''<section class="discovery-search"><h2>What are you curious about?</h2><p><em>A place, a people, a belief, an idea...</em></p><div class="searchbox"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="10.5" cy="10.5" r="6"/><path d="m15 15 5 5"/></svg><input data-catalogue-search type="search" aria-label="Search the human past" placeholder="Search the human past..."><button type="button" data-search-clear aria-label="Clear search" hidden>×</button></div>'''
    if topic_buttons:content+='<div id="topic-picker"><p class="topic-prompt"><strong>Not sure where to begin?</strong><em>Select one or more topics</em></p><div class="filters">'+topic_buttons+'</div></div>'
    content+='<div id="results" hidden><div class="results-head"><span role="status"></span><button data-clear>Clear</button></div><div class="result-list journal">'+''.join(rows)+'</div><a data-all hidden><span data-all-label></span> <span class="inline-arrow" aria-hidden="true">→</span></a></div></section>'
    if rows:
        content += """
<div class="surprise">
  <p class="surprise-prompt"><strong>Still unsure?</strong></p>
  <button type="button" id="surprise" aria-controls="surprise-result" aria-expanded="false">
    <img src="shuffle.png" alt="" width="959" height="725">
    Surprise me!
  </button>
  <p class="sr-only" role="status" id="surprise-status"></p>
  <div id="surprise-result" class="journal" hidden></div>
</div>"""
    if quick:content+='<section class="quick"><header><h2>A LITTLE TIME TRAVEL</h2><p>Don’t have much time? There’s always room for a little curiosity.</p></header><div class="quick-list journal">'+''.join(discovery_card(m) for m in quick)+'<a href="../articles/index.html?type=quick-read#all-articles">Explore our Quick Reads <span class="inline-arrow" aria-hidden="true">→</span></a></div></section>'
    page=shell('Begin Exploring',content,'../',homepage,destinations,article={'accent':'#4d6393','description':'Discover the human past with Mnemosyne.'}, home_back=True)
    discovery_stylesheet = 'discovery.css?v=16'
    discovery_script = 'discovery.js?v=3'
    page=page.replace('class="article-page"','class="article-page discovery"').replace('</head>',f'<link rel="stylesheet" href="../assets/publishing/catalogue.css?v=14"><link rel="stylesheet" href="../assets/publishing/articles.css?v=latest20"><link rel="stylesheet" href="{discovery_stylesheet}"><script defer src="../assets/publishing/publication-search.js?v=2"></script><script defer src="{discovery_script}"></script></head>')
    (ROOT/'explore/index.html').write_text(page)
    refresh_home_explore(latest_markup, questions_markup, discovery_stylesheet, discovery_script)
    add_footer(config['copyright'])

def add_footer(copyright):
    import re
    pages=[ROOT/'index.html',*ROOT.glob('*/index.html'),*ROOT.glob('articles/*/index.html')]
    for page in pages:
        prefix='../'*len(page.parent.relative_to(ROOT).parts)
        links=''.join(f'<a href="{prefix}about/index.html#{anchor}">{label}</a>' for anchor,label in [('mission','Our goals'),('ethics','Ethical standards'),('author','About the author'),('collaboration','Contact')])
        footer=f'<footer class="site-footer"><a href="{prefix}index.html"><img src="{prefix}assets/publishing/wordmark.png" alt="Mnemosyne home"></a><nav aria-label="Footer">{links}</nav><small>{h(copyright)}</small></footer>'
        data=re.sub(r'<footer class="site-footer">.*?</footer>','',page.read_text(),flags=re.S)
        if 'site-footer.css' not in data:data=data.replace('</head>',f'<link rel="stylesheet" href="{prefix}assets/publishing/site-footer.css?v=3"></head>')
        if 'assets/css/interface.css' not in data:
            data=data.replace('</head>',f'<link rel="stylesheet" href="{prefix}assets/css/interface.css?v=6"></head>')
        if 'assets/css/site-navigation.js' not in data:
            data=data.replace('</head>',f'<script defer src="{prefix}assets/css/site-navigation.js?v=2"></script></head>')
        page.write_text(data.replace('</body>',footer+'</body>'))
