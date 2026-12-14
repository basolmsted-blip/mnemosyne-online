"""Generate article, discovery and editorial proofs from publication manifests."""
from pathlib import Path
import argparse
import json

from datetime import datetime

import discovery
from components import banner, catalogue, publication, shell

ROOT = Path(__file__).resolve().parent.parent



def publication_order(meta):
    """Order by original release instant, or by approved order for undated records."""
    if meta.get('published_at'):
        value = datetime.fromisoformat(meta['published_at'].replace('Z', '+00:00'))
        if value.utcoffset() is None:
            raise ValueError(f'{meta["id"]}: published_at must include a timezone')
        return (0, -value.timestamp(), meta.get('editorial_order', 0))
    if 'editorial_order' not in meta:
        raise ValueError(f'{meta["id"]}: set published_at or an approved editorial_order')
    return (1, meta['editorial_order'], 0)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--proofs', action='store_true', help='generate local banner specimens')
    parser.add_argument('--discovery-only', action='store_true', help='Refresh discovery surfaces without regenerating archived articles')
    args = parser.parse_args()
    homepage = (ROOT / 'index.html').read_text(encoding='utf-8')
    destinations = json.loads((ROOT / 'publishing/discovery.json').read_text(encoding='utf-8'))['navigation']
    manifests = [json.loads(path.read_text(encoding='utf-8'))
                 for path in sorted((ROOT / 'publishing/manifests').glob('*.json'))]
    order = [publication_order(meta) for meta in manifests]
    if len(order) != len(set(order)):
        raise ValueError('Provide distinct editorial order values for identical publication timestamps or undated records')
    manifests.sort(key=publication_order)
    by_id = {meta['id']: meta for meta in manifests}
    for meta in ([] if args.discovery_only else manifests):
        path = ROOT / meta['path'] / 'index.html'
        prefix = '../' * len(path.parent.relative_to(ROOT).parts)
        path.parent.mkdir(parents=True, exist_ok=True)
        page = publication(meta, by_id, prefix)
        path.write_text(shell(meta['title'], page, prefix, homepage, destinations, article=meta), encoding='utf-8')

    listing = shell('Articles', catalogue(manifests), '../', homepage, destinations, discovery=True)
    (ROOT / 'articles/index.html').write_text(listing, encoding='utf-8')

    discovery.build(manifests, homepage, destinations)

    if args.proofs and manifests:
        proofs = ''.join(f'<section class="catalog banner-proof"><h2>Type {kind}</h2>'
                         f'{banner(manifests[0], kind, "../")}</section>' for kind in 'ABC')
        (ROOT / 'publishing/banners.html').write_text(
            shell('Banner proofs', proofs, '../', homepage, destinations, discovery=True), encoding='utf-8')
    metadata = [{k: v for k, v in meta.items() if k in (
        'id', 'title', 'subtitle', 'author', 'date', 'collection', 'type', 'discipline',
        'institution', 'institution_logo', 'accent', 'path', 'description', 'tags', 'thumbnail',
        'thumbnail_width', 'thumbnail_height', 'published_at', 'editorial_order')}
        for meta in manifests]
    (ROOT / 'publishing/publications.json').write_text(json.dumps(metadata, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main()
