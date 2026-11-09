"""Refresh manually verified site notes without copying gallery descriptions."""
import json
from pathlib import Path

root = Path(__file__).resolve().parents[1]
path = root / 'sources.json'
items = json.loads(path.read_text(encoding='utf-8'))
sites = [
    {'section':'웹사이트 직접 분석 · 사례','name':'Onlines — 에이전시 웹사이트','url':'https://onlines.com.ar/',
     'tags':['화면 구성','웹사이트','에이전시','서비스 소개','팀','포트폴리오','문의','SVG','Canvas','WordPress'],
     'note':'원본 페이지의 서비스·팀·프로젝트 구성을 확인했습니다. 공개 HTML에 canvas·SVG와 WordPress 테마 자산 경로가 있습니다.'},
    {'section':'웹사이트 직접 분석 · 사례','name':'Mathias Adolfsson — 크리에이티브 엔지니어','url':'https://mathiasadolfsson.dev/',
     'tags':['화면 구성','웹사이트','개인 사이트','포트폴리오','크리에이티브 개발','About','SVG','Nuxt'],
     'note':'원본 HTML에서 이름·About 조작·SVG와 /_nuxt/ 스크립트 경로를 확인했습니다. 동적 콘텐츠는 추가 관찰이 필요합니다.'},
    {'section':'웹사이트 직접 분석 · 사례','name':'Melike Turgut — 제품 디자이너 포트폴리오','url':'https://meliketurgut.com/',
     'tags':['화면 구성','웹사이트','개인 사이트','포트폴리오','제품 디자인','경력','스토리텔링','챕터','내비게이션','버튼','SVG'],
     'note':'원본 페이지에서 경력을 챕터로 소개하며 About 등 버튼과 내비게이션을 제공합니다. 공개 HTML에서 전환 스크립트 경로를 확인했습니다.'},
    {'section':'웹사이트 직접 분석 · 사례','name':'Carter Ogunsola — 크리에이티브 개발 포트폴리오','url':'https://carterogunsola.com/',
     'tags':['화면 구성','웹사이트','개인 사이트','포트폴리오','프로젝트','검색','명령 팔레트','키보드 단축키','테마','다크 모드','실험실','Astro','Canvas','SVG'],
     'note':'원본 페이지의 프로젝트 목록, 검색, 키보드 안내와 테마 선택을 확인했습니다. HTML에 Astro 경로·canvas·SVG가 있습니다. 원본은 외부 iframe 삽입을 제한합니다.'},
]
by_url = {x['url']: x for x in sites}
items = [by_url.pop(item.get('url'), item) for item in items]
items.extend(by_url.values())
path.write_text(json.dumps(items, ensure_ascii=False, indent=2)+'\n', encoding='utf-8', newline='\n')
