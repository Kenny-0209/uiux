"""Index the public Creative catalog as links, not component source code."""
from collections import Counter
from html import unescape
import json
from pathlib import Path
import re
from urllib.request import Request, urlopen
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]
SITE = 'https://www.originkit.dev'
HEADERS = {'User-Agent': 'Mozilla/5.0'}

def fetch(path):
    with urlopen(Request(SITE + path, headers=HEADERS), timeout=30) as response:
        return response.read().decode('utf-8')

CATEGORIES = {
    'image-gallery': ('이미지 갤러리', ['갤러리', '이미지', '화면 구성']),
    'interactive-elements': ('인터랙티브 요소', ['인터랙션', 'UI 요소']),
    'animation': ('애니메이션', ['모션', '애니메이션']),
    'background-animation': ('배경', ['배경', '애니메이션']),
    'games': ('게임', ['게임', '인터랙션']),
    'text': ('텍스트', ['텍스트', '타이포그래피']),
    'button': ('버튼', ['버튼', 'UI 패턴']),
    'border': ('테두리', ['테두리', '시각 효과']),
    'image': ('이미지', ['이미지', '시각 효과']),
    'cursor': ('커서', ['커서', '마우스']),
    'loader': ('로딩', ['로딩', '상태 표시']),
}
TERMS = {
    'scroll': ['스크롤'], 'parallax': ['패럴랙스', '스크롤'],
    'hover': ['호버'], 'click': ['클릭'], 'drag': ['드래그'], 'swipe': ['스와이프'],
    'cursor': ['커서', '마우스'], 'pointer': ['포인터'], 'magnetic': ['마그네틱'],
    'button': ['버튼'], 'link': ['링크'], 'navigation': ['내비게이션'], 'menu': ['메뉴'],
    'gallery': ['갤러리'], 'carousel': ['캐러셀'], 'slider': ['슬라이더'],
    'image': ['이미지'], 'photo': ['사진'], 'card': ['카드'], 'grid': ['그리드'],
    'text': ['텍스트'], 'typography': ['타이포그래피'], 'word': ['문자'], 'letter': ['글자'],
    'reveal': ['드러내기'], 'fade': ['페이드'], 'slide': ['슬라이드'],
    'flip': ['뒤집기'], 'rotate': ['회전'], 'rotation': ['회전'], 'zoom': ['줌'],
    'morph': ['모핑', '변형'], 'blur': ['블러'], 'distortion': ['왜곡'],
    'loading': ['로딩'], 'loader': ['로딩'], 'progress': ['진행'],
    'particle': ['파티클'], 'wave': ['물결'], 'ripple': ['파문'],
    'fluid': ['유체'], 'liquid': ['액체'], 'water': ['물'], 'smoke': ['연기'],
    'glow': ['발광'], 'gradient': ['그라데이션'], 'pixel': ['픽셀'],
    '3d': ['3D'], 'webgl': ['WebGL'], 'shader': ['셰이더'], 'canvas': ['캔버스'],
    'svg': ['SVG'], 'spring': ['스프링'], 'physics': ['물리'],
    'light': ['빛'], 'shadow': ['그림자'], 'noise': ['노이즈'],
    'ribbon': ['리본'], 'circle': ['원형'], 'ring': ['링'],
    'star': ['별'], 'space': ['우주'], 'globe': ['지구본'],
    'music': ['음악'], 'audio': ['오디오'], 'video': ['영상'],
    'background': ['배경'], 'border': ['테두리'], 'animation': ['애니메이션'],
}

def get_catalog(document):
    parts = []
    for raw in re.findall(r'self\.__next_f\.push\((\[[^<]*?\])\)</script>', document):
        try:
            frame = json.loads(raw)
            if len(frame) > 1 and isinstance(frame[1], str):
                parts.append(frame[1])
        except (TypeError, ValueError):
            continue
    joined = ''.join(parts)
    pattern = r'\{"name":"[^"\\]+","displayName":"[^"\\]+","kind":"component","category":'
    found = {}
    decoder = json.JSONDecoder()
    for match in re.finditer(pattern, joined):
        try:
            item, _ = decoder.raw_decode(joined[match.start():])
        except ValueError:
            continue
        slug = item.get('name', '')
        if not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', slug):
            raise ValueError(f'Unexpected slug {slug!r}')
        if item.get('category') not in CATEGORIES:
            raise ValueError(f'New category {item.get("category")!r}')
        if slug in found and found[slug].get('category') != item['category']:
            raise ValueError(f'Conflicting category for {slug}')
        found[slug] = item
    return found

def main():
    catalog = get_catalog(fetch('/creative'))
    sitemap = ElementTree.fromstring(fetch('/sitemap.xml'))
    sitemap_paths = {element.text.rstrip('/').split('/components/', 1)[1] for element in sitemap.iter()
                     if element.tag.endswith('loc') and element.text and '/components/' in element.text}
    def component_path(item):
        parent, variation = item.get('parentSlug'), item.get('variationKey')
        if parent and variation:
            if not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', parent) or not re.fullmatch(r'[a-z0-9]+', variation):
                raise ValueError('Unexpected variation path')
            return parent+'/'+variation
        return item['name']
    catalog_paths = {component_path(item) for item in catalog.values()}
    if not catalog or catalog_paths != sitemap_paths:
        raise ValueError(f'Catalog/sitemap mismatch: catalog={len(catalog_paths)}, sitemap={len(sitemap_paths)}, missing={len(sitemap_paths-catalog_paths)}, extra={len(catalog_paths-sitemap_paths)}')
    rows = []
    for slug, item in sorted(catalog.items(), key=lambda x: x[1]['displayName'].casefold()):
        category = item['category']
        label, base_tags = CATEGORIES[category]
        source_categories = item.get('categories') or [category]
        tags = ['originkit', 'Origin Kit', 'Creative', category, label, *base_tags,
                item['displayName'], slug]
        for extra in source_categories:
            if extra in CATEGORIES:
                tags.extend([extra, CATEGORIES[extra][0], *CATEGORIES[extra][1]])
        search_text = unescape(' '.join([slug.replace('-', ' '), item['displayName'],
                                         item.get('description') or ''])).lower()
        for term, translations in TERMS.items():
            if re.search(r'(?<![a-z0-9])'+re.escape(term)+r'(?:s|ing|ed)?(?![a-z0-9])', search_text):
                tags.extend([term, *translations])
        rows.append({'section': 'Originkit · '+label, 'name': item['displayName'],
                     'url': SITE+'/components/'+component_path(item), 'tags': list(dict.fromkeys(tags)),
                     'note': '원본 분류와 이름을 기준으로 정리한 링크입니다. 소스 코드는 원본의 로그인 및 제공 조건을 확인하세요.'})
    path = ROOT/'sources.json'
    existing = json.loads(path.read_text(encoding='utf-8'))
    existing = [row for row in existing if not row.get('section', '').startswith('Originkit · ')]
    path.write_text(json.dumps(existing + rows, ensure_ascii=False, indent=2)+'\n', encoding='utf-8', newline='\n')
    print('catalog:', len(rows), 'categories:', dict(Counter(x['category'] for x in catalog.values())))
    print('sitemap coverage:', len(sitemap_paths), 'missing:', len(sitemap_paths-catalog_paths))

if __name__ == '__main__':
    main()
