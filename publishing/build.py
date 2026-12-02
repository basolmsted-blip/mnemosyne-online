"""Generate article, discovery and editorial proofs from publication manifests."""
from pathlib import Path
import argparse
import json
import re

from components import banner, publication, shell

ROOT = Path(__file__).resolve().parent.parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--proofs', action='store_true', help='generate local banner specimens')
    args = parser.parse_args()
    homepage = (ROOT / 'index.html').read_text(encoding='utf-8')
    destinations = json.loads(re.search(r'const release = (\{.*?\});', homepage)[1])['navigation']
    manifests = [json.loads(path.read_text(encoding='utf-8'))
                 for path in sorted((ROOT / 'publishing/manifests').glob('*.json'))]
    by_id = {meta['id']: meta for meta in manifests}
    for meta in manifests:
        path = ROOT / meta['path'] / 'index.html'
        prefix = '../' * len(path.parent.relative_to(ROOT).parts)
        path.parent.mkdir(parents=True, exist_ok=True)
        page = publication(meta, by_id, prefix)
        path.write_text(shell(meta['title'], page, prefix, homepage, destinations, article=meta), encoding='utf-8')

    cards = ''.join(banner(meta, 'B', '../') for meta in manifests)
    listing = ('<section class="catalog"><h1>Articles</h1><label>Search articles '
               '<input type="search" placeholder="Title, subject, or author"></label>'
               f'{cards}<p role="status" hidden>No matching articles.</p></section>')
    (ROOT / 'articles/index.html').write_text(shell('Articles', listing, '../', homepage, destinations), encoding='utf-8')

    if args.proofs and manifests:
        proofs = ''.join(f'<section class="catalog"><h2>Type {kind}</h2>'
                         f'{banner(manifests[0], kind, "../")}</section>' for kind in 'ABC')
        (ROOT / 'publishing/banners.html').write_text(shell('Banner proofs', proofs, '../', homepage, destinations), encoding='utf-8')
    metadata = [{k: v for k, v in meta.items() if k in (
        'id', 'title', 'subtitle', 'author', 'date', 'collection', 'type', 'discipline',
        'institution', 'institution_logo', 'accent', 'path', 'description', 'tags', 'thumbnail')}
        for meta in manifests]
    (ROOT / 'publishing/publications.json').write_text(json.dumps(metadata, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main()
