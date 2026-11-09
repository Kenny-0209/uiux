"""Import pinned open-source examples from the user's reference list.

Only metadata and permitted source/preview assets are copied. Minimal Gallery
is linked as a source because its terms prohibit republishing its gallery.
"""
import html
import io
import json
import re
import tarfile
import urllib.parse
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXAMPLES = ROOT / 'examples'
ICON_REV = '347b03062c6709612829fe06213f948a47ccd7b4'
SHI_REV = 'ba617b72bb39f84cfd2ddf4148d6f9c8d88ca291'
TWEEN_REV = '2f91a42f7c4a11e11dc823ee838200be52e9bc42'
SKILLS_REV = 'dfc8ff6a95e34cd04e9c53a4f02358aaea5f943c'


def get(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'uiux-source-archive/1.0'})
    with urllib.request.urlopen(req, timeout=45) as response:
        return response.read()


def raw(repo, rev, path):
    return f'https://raw.githubusercontent.com/{repo}/{rev}/{path}'


def write_json(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')


def build_icons():
    repo = 'Avijit07x/animateicons'
    catalog = json.loads(get(raw(repo, ICON_REV, 'public/r/catalog.json')))
    registry = json.loads(get(raw(repo, ICON_REV, 'registry.json')))
    entries = {item['name']: item for item in registry['items']}
    bundle = get('https://registry.npmjs.org/@animateicons/vanilla/-/vanilla-0.2.0.tgz')
    archive = tarfile.open(fileobj=io.BytesIO(bundle), mode='r:gz')
    paths = set(archive.getnames())
    for name in ('lucide', 'huge'):
        (EXAMPLES/'anic'/f'{name}.js').write_bytes(archive.extractfile(f'package/dist/cdn/{name}.js').read())
    (EXAMPLES/'anic'/'LICENSE.txt').write_bytes(get(raw(repo, ICON_REV, 'LICENSE')))
    (EXAMPLES/'anic'/'NOTICES.md').write_bytes(get(raw(repo, ICON_REV, 'THIRD_PARTY_NOTICES.md')))
    translation = {'Medical':'의료','Tools':'도구','Notification':'알림','Communication':'소통','Media':'미디어','Navigation':'탐색','Security':'보안','Arrows':'화살표','Weather':'날씨','Social':'소셜','Files':'파일','Editing':'편집','Commerce':'쇼핑','Finance':'금융','Design':'디자인','Development':'개발','Time':'시간','User':'사용자','Users':'사용자','Devices':'기기','Shapes':'도형','Home':'홈','Food':'음식','Travel':'여행','Education':'교육','Nature':'자연','Interface':'인터페이스','General':'일반'}
    keywords = {'search':'검색','loading':'로딩','loader':'로딩','heart':'하트','like':'좋아요','check':'체크','close':'닫기','menu':'메뉴','arrow':'화살표','camera':'카메라','play':'재생','pause':'일시정지','user':'사용자','settings':'설정','alert':'경고','warning':'경고','lock':'잠금','calendar':'달력','file':'파일','download':'다운로드','upload':'업로드','mail':'메일','message':'메시지','chat':'채팅','phone':'전화','copy':'복사','share':'공유','cart':'장바구니','trash':'삭제','edit':'편집','filter':'필터','visibility':'표시','time':'시간','notification':'알림','home':'홈','chart':'차트','image':'이미지','sound':'소리','music':'음악','volume':'음량','refresh':'새로고침','zoom':'확대','add':'추가','delete':'삭제'}
    result = []
    for item in catalog['icons']:
        lib,name,reg = item['library'],item['name'],item['registryName']
        source = entries[reg]['files'][0]['path']
        if f'package/dist/{lib}/{name}.js' not in paths:
            raise RuntimeError(f'Vanilla package lacks {lib}/{name}')
        if not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', name):
            raise ValueError(f'Unexpected icon name: {name}')
        wordset = {str(x).lower() for x in [name,*item.get('keywords',[])]}
        words = set(re.split(r'[-\s]+',name)) | wordset
        tags = ['아이콘','SVG','애니메이션','호버','React','AnimateIcons',lib,*item.get('category',[]),*item.get('keywords',[])]
        tags += [translation[c] for c in item.get('category',[]) if c in translation]
        tags += [v for k,v in keywords.items() if k in words]
        result.append({'id':'anic-'+reg,'name':name.replace('-',' ')+' · '+lib,'english':name,'category':'모션과 인터랙션',
            'description':'원본 아이콘에 포인터를 올리거나 눌러 애니메이션을 확인합니다.','tags':list(dict.fromkeys(tags)),
            'preview':f'./examples/anic/index.html?lib={lib}&name={name}',
            'sourceName':'AnimateIcons','sourceUrl':f'https://github.com/{repo}/blob/{ICON_REV}/{source}',
            'codePath':raw(repo, ICON_REV, source),'license':'MIT · 원형 고지 포함','licensePath':'./examples/anic/LICENSE.txt',
            'codeFiles':[{'label':'제3자 라이선스 고지','path':'./examples/anic/NOTICES.md'}],
            'adaptation':'공식 Vanilla 0.2.0 원본 빌드로 표시하며 패널용 래퍼와 조작을 연결했습니다.',
            'platforms':[],'platformNote':'모바일·키보드별 실제 조작은 별도 확인 필요','requiresGPU':False})
    if len(result) != catalog['total']:
        raise ValueError('Icon catalog count mismatch')
    write_json(EXAMPLES/'anic.json', result)
    return len(result)


class SectionCapture(HTMLParser):
    def __init__(self, text):
        super().__init__(convert_charrefs=False)
        self.text, self.stack, self.sections = text, [], []
        self.lines = [0]
        for match in re.finditer('\n',text): self.lines.append(match.end())
    def position_offset(self):
        line,col = self.getpos(); return self.lines[line-1]+col
    def handle_starttag(self, tag, attrs):
        if tag == 'section': self.stack.append(self.position_offset())
    def handle_endtag(self, tag):
        if tag == 'section' and self.stack:
            start = self.stack.pop(); self.sections.append(self.text[start:self.position_offset()+len('</section>')])


def build_shi():
    repo='psychosomat/ShiUI'
    site=get('https://shi-ui.vercel.app/').decode('utf-8')
    astro=get(raw(repo,SHI_REV,'src/pages/index.astro')).decode('utf-8')
    tree=json.loads(get(f'https://api.github.com/repos/{repo}/git/trees/{SHI_REV}?recursive=1'))['tree']
    available={x['path'] for x in tree if x['type']=='blob'}
    scripts=re.findall(r'<script>(.*?)</script>',site,re.S)
    if len(scripts)<2 or 'Astro' not in scripts[0] or 'astro-island' not in scripts[1]: raise ValueError('Astro boot scripts changed')
    (EXAMPLES/'shi'/'astro.js').write_text('\n'.join(scripts[:2]),encoding='utf-8')
    css=re.search(r'href="(/_astro/index\.[^"]+\.css)"',site)
    if not css: raise ValueError('SHIUI stylesheet not found')
    preview=EXAMPLES/'shi'/'index.html'
    text=preview.read_text(encoding='utf-8')
    text=re.sub(r'https://shi-ui\.vercel\.app/_astro/index\.[^" ]+\.css','https://shi-ui.vercel.app'+css.group(1),text)
    preview.write_text(text,encoding='utf-8')
    cards={};result=[]
    for article in re.findall(r'<article\b.*?</article>',site,re.I|re.S):
        m=re.search(r'№\s*(\d+)\s*—\s*([A-Za-z0-9]+)',article)
        if not m: continue
        num,name=m.group(1),m.group(2);key='element-'+num.zfill(3)
        path='src/components/ui/'+name+'.tsx'
        if path not in available: raise ValueError('Missing SHI source '+path)
        clean=re.sub(r'<script\b[^>]*>.*?</script>','',article,flags=re.I|re.S)
        clean=clean.replace('="/_astro/','="https://shi-ui.vercel.app/_astro/')
        cards[key]=clean
        parts=re.findall(r'[A-Z]?[a-z]+|[A-Z]+(?=[A-Z]|$)',name)
        labels={'button':'버튼','checkbox':'체크박스','toggle':'토글','switch':'스위치','radio':'라디오','input':'입력','field':'입력','select':'선택','slider':'슬라이더','search':'검색','tab':'탭','tabs':'탭','accordion':'아코디언','tooltip':'툴팁','popover':'팝오버','dialog':'대화상자','modal':'모달','card':'카드','badge':'배지','tag':'태그','chip':'태그','avatar':'프로필','loading':'로딩','spinner':'로딩','progress':'진행','alert':'알림','toast':'알림','link':'링크','arrow':'화살표','navigation':'내비게이션','menu':'메뉴','pagination':'페이지네이션','table':'표','form':'폼','upload':'업로드','file':'파일','icon':'아이콘','list':'목록','text':'텍스트','copy':'복사','calendar':'달력','date':'날짜','color':'색상','stepper':'단계','skeleton':'스켈레톤'}
        tags=['UI 요소','컴포넌트','React','SHIUI',name,*parts]
        tags += [labels[p.lower()] for p in parts if p.lower() in labels]
        use=re.search(r'<b[^>]*>Use\s*—\s*</b>\s*(.*?)</p>',article,re.I|re.S)
        usage=html.unescape(re.sub(r'<[^>]+>',' ',use.group(1))).strip() if use else ''
        description='SHIUI 원본 요소의 형태와 제공되는 동작을 살펴봅니다.' + (' 원본 사용 설명: '+usage if usage else '')
        result.append({'id':'shi-'+key,'name':name+' · SHIUI','english':name,'category':'UI 패턴',
            'description':description,'tags':list(dict.fromkeys(tags)),
            'preview':'./examples/shi/index.html?id='+key,'sourceName':'SHIUI','sourceUrl':f'https://github.com/{repo}/blob/{SHI_REV}/{path}',
            'codePath':raw(repo,SHI_REV,path),'license':'ISC · 원본 표기','adaptation':'원본 사이트의 개별 렌더링 HTML을 패널에 연결합니다. 스타일과 동작 모듈은 원본 사이트에서 불러옵니다.',
            'networkRequired':True,'requiresGPU':False,'platforms':[],'platformNote':'기기별 조작 검증 전'})
    sections=SectionCapture(site);sections.feed(site)
    blocks=[]
    for section in sections.sections:
        m=re.search(r'Block\s+(\d{2})\s*—\s*([^<]+)',section[:700])
        if m: blocks.append((int(m.group(1)),html.unescape(m.group(2)).strip(),section))
    archive=tarfile.open(fileobj=io.BytesIO(get(f'https://codeload.github.com/{repo}/tar.gz/{SHI_REV}')),mode='r:gz')
    block_sources={}
    for member in archive.getmembers():
        if '/src/components/blocks/' not in member.name or not member.name.endswith('.astro'): continue
        content=archive.extractfile(member).read().decode('utf-8')
        label=re.search(r'Block\s+(\d+)\s*—\s*([^<\n]+)',content)
        if label: block_sources[(int(label.group(1)),html.unescape(label.group(2)).strip())]=Path(member.name).stem
    blocks.sort()
    if not blocks: raise ValueError('SHI blocks not found')
    for index,(num,title,section) in enumerate(blocks,1):
        name=block_sources.get((num,title))
        if not name: raise ValueError(f'SHI block source not matched: {num} {title}')
        key='block-'+str(index).zfill(3);path='src/components/blocks/'+name+'.astro'
        if path not in available: raise ValueError('Missing SHI block '+path)
        cards[key]=section.replace('="/_astro/','="https://shi-ui.vercel.app/_astro/')
        result.append({'id':'shi-'+key,'name':title+' · SHIUI 블록','english':name,'category':'화면 구성',
            'description':'SHIUI 원본 블록의 구성과 제공되는 조작을 살펴봅니다.','tags':['화면 구성','레이아웃','블록','SHIUI',title,name],
            'preview':'./examples/shi/index.html?id='+key,'sourceName':'SHIUI','sourceUrl':f'https://github.com/{repo}/blob/{SHI_REV}/{path}',
            'codePath':raw(repo,SHI_REV,path),'license':'ISC · 원본 표기','adaptation':'SHIUI 실제 블록을 패널로 표시합니다. 원본 스타일 및 동작 모듈과 외부 에셋은 네트워크가 필요합니다.',
            'networkRequired':True,'requiresGPU':False,'platforms':[],'platformNote':'기기별 조작 검증 전'})
    # The kit's footer is a block but does not have a numbered section header.
    footers=re.findall(r'<footer\b.*?</footer>',site,re.I|re.S)
    if len(footers)==1 and 'src/components/blocks/FooterInk.astro' in available:
        key='block-'+str(len(blocks)+1).zfill(3);path='src/components/blocks/FooterInk.astro';cards[key]=footers[0].replace('="/_astro/','="https://shi-ui.vercel.app/_astro/')
        result.append({'id':'shi-'+key,'name':'Footer · SHIUI 블록','english':'FooterInk','category':'화면 구성','description':'SHIUI 원본 푸터 블록을 살펴봅니다.','tags':['화면 구성','레이아웃','블록','푸터','footer','SHIUI'],'preview':'./examples/shi/index.html?id='+key,'sourceName':'SHIUI','sourceUrl':f'https://github.com/{repo}/blob/{SHI_REV}/{path}','codePath':raw(repo,SHI_REV,path),'license':'ISC · 원본 표기','adaptation':'원본 푸터 HTML을 패널에 연결합니다.','networkRequired':True,'requiresGPU':False,'platforms':[],'platformNote':'기기별 조작 검증 전'})
    write_json(EXAMPLES/'shi'/'cards.json',cards)
    write_json(EXAMPLES/'shi.json',result)
    return len(result),len(blocks)


def build_tween():
    repo='StaticMania/tween-ui'
    registry=json.loads(get(raw(repo,TWEEN_REV,'apps/docs/public/r/registry.json')))
    tree=json.loads(get(f'https://api.github.com/repos/{repo}/git/trees/{TWEEN_REV}?recursive=1'))['tree']
    paths={item['path'] for item in tree if item['type']=='blob'}
    result=[]
    for entry in registry['items']:
        name=entry['name']
        if entry.get('type')=='registry:example' or not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*',name): continue
        path='apps/docs/registry/tweenui/'+name+'.tsx'
        if path not in paths: continue
        component_doc='apps/docs/content/1.component/'+name+'.mdx'
        block_doc='apps/docs/content/2.block/'+name+'.mdx'
        if component_doc in paths: kind='component';cat='모션과 인터랙션'
        elif block_doc in paths: kind='block';cat='화면 구성'
        else: continue
        words=re.split(r'[-\s]+',name)
        tags=['Tween UI','React','모션','애니메이션',name,*words,'컴포넌트' if kind=='component' else '화면 구성']
        for term,korean in [('button','버튼'),('card','카드'),('search','검색'),('tabs','탭'),('tooltip','툴팁'),('slider','슬라이더'),('modal','모달'),('carousel','캐러셀'),('navbar','내비게이션'),('pricing','가격'),('footer','푸터'),('loader','로딩'),('text','텍스트'),('scroll','스크롤')]:
            if term in words: tags.append(korean)
        result.append({'id':'tween-'+name,'name':entry.get('title',name)+' · Tween UI','english':name,'category':cat,
            'description':entry.get('description','Tween UI 원본 미리보기입니다.'),'tags':list(dict.fromkeys(tags)),
            'preview':'https://tween-ui.vercel.app/preview/'+name,'sourceName':'Tween UI','sourceUrl':f'https://tween-ui.vercel.app/{kind}/{name}',
            'codePath':raw(repo,TWEEN_REV,path),'license':'MIT','licensePath':'./examples/tween/LICENSE.txt',
            'adaptation':'Tween UI 원본 사이트의 독립 미리보기를 표시합니다. 코드 링크는 수집한 시점의 고정 리비전입니다.',
            'remote':True,'networkRequired':True,'requiresGPU':False,'platforms':[],'platformNote':'기기별 조작 검증 전'})
    (EXAMPLES/'tween'/'LICENSE.txt').write_bytes(get(raw(repo,TWEEN_REV,'LICENSE')))
    write_json(EXAMPLES/'tween.json',result)
    return len(result)


def build_sources():
    path=ROOT/'sources.json'; data=json.loads(path.read_text(encoding='utf-8'))
    sources=[{'section':'디자인 원천 · 신규','name':'AnimateIcons — 움직이는 아이콘','url':'https://animateicons.in/','tags':['아이콘','SVG','애니메이션','React']},
      {'section':'디자인 원천 · 신규','name':'SHIUI — 요소와 블록','url':'https://shi-ui.vercel.app/','tags':['UI','컴포넌트','화면 구성','React']},
      {'section':'디자인 원천 · 신규','name':'Tween UI — 컴포넌트와 블록','url':'https://tween-ui.vercel.app/','tags':['UI','React','모션','GSAP']},
      {'section':'디자인 원천 · 신규','name':'Minimal Gallery — 디자인 참고','url':'https://minimal.gallery/','tags':['웹 디자인','레이아웃','갤러리'],'note':'원본 갤러리 링크. 이미지와 설명의 공개 재배포는 원본 약관을 확인하세요.'},
      {'section':'개발 스킬 · 후보','name':'react-frontend-skills — PyModel 저장소 (후보)','url':'https://github.com/PyModel/react-frontend-skills','tags':['React','개발','스킬'],'note':'이미지에 저장소 주소가 없어 동명의 공개 저장소를 후보로 연결했습니다.'}]
    tree=json.loads(get(f'https://api.github.com/repos/PyModel/react-frontend-skills/git/trees/{SKILLS_REV}?recursive=1'))['tree']
    for item in tree:
        p=item['path']
        if item['type']!='blob' or not p.startswith('skills/') or not p.endswith('.md'): continue
        parts=p.split('/');topic=parts[1];title=parts[-1].removesuffix('.md')
        sources.append({'section':'개발 스킬 · 후보','name':f'{topic} / {title}','url':f'https://github.com/PyModel/react-frontend-skills/blob/{SKILLS_REV}/{p}',
                        'tags':['react-frontend-skills',topic,*re.split(r'[-_]',title)],'note':'동명 저장소의 참고 문서입니다. 스킬을 설치하거나 실행하지 않습니다.'})
    known={x.get('url') for x in data}
    for entry in sources:
        if entry['url'] not in known: data.append(entry);known.add(entry['url'])
    write_json(path,data)
    return len(sources)-5


if __name__=='__main__':
    print('AnimateIcons',build_icons())
    print('SHIUI',build_shi())
    print('Tween UI',build_tween())
    print('frontend skill documents',build_sources())
