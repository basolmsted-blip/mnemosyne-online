"""Run after regenerating Explore to keep the static homepage in sync."""
from pathlib import Path
root = Path(__file__).resolve().parent
page = (root/'explore/index.html').read_text().replace('../','').replace('"shuffle.png"','"explore/shuffle.png"').replace('"discovery.', '"explore/discovery.')
page = page.replace('Begin Exploring | Mnemosyne','Mnemosyne').replace('assets/css/site-navigation.js','assets/css/landing.js?v=3').replace('</head>','<link rel="stylesheet" href="assets/css/landing.css?v=4"></head>')
page = page.replace('class="article-page discovery"', 'id="home" class="article-page discovery at-home"')
page = page.replace('href="index.html"', 'href="#home"').replace('href="explore/index.html"', 'href="#explore"')
page = page.replace('mnemosyne-logo-dark.webp','mnemosyne-logo-dark.png')
logo = '<span class="wordmark"><img src="assets/images/homepage/mnemosyne-official-logo.png" alt="Mnemosyne"></span>'
page = page.replace('<img alt="Mnemosyne home" src="assets/publishing/wordmark.png">',logo)
page = page.replace('<div class="article-bar">','''<div class="article-bar">
<a class="home-icon" href="#home"><img src="assets/images/homepage/mnemosyne-logo-dark.png" alt="Mnemosyne home"></a>''')
page = page.replace('<main>',f'''<section class="landing" aria-label="Mnemosyne">
<div>{logo}
<a class="begin" href="#explore">Begin exploring <svg class="chevron" viewBox="0 0 36 20" aria-hidden="true"><path d="M1 1L18 18L35 1" stroke="currentColor" stroke-width="2" fill="none"/></svg></a>
</div></section>
<main id="explore" tabindex="-1">''')
(root/'index.html').write_text('\n'.join(line.rstrip() for line in page.splitlines()) + '\n')
