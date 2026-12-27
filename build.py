"""Build public HTML from content/*.md and cached index records. Standard library only."""
import html, json, re, shutil, unicodedata
from pathlib import Path
from urllib.parse import urlsplit
ROOT = Path(__file__).resolve().parent
OUT = ROOT / '_site'
PAGES = [('index','Home','bio'),('research','Research','research'),('publications','Publications','publications'),('teaching','Teaching','teaching'),('talks','Talks','talks'),('media','Media','media'),('service','Service','service'),('personal','Personal','personal'),('contact','Contact','contact')]
E=html.escape
def norm(s):return ''.join(c for c in unicodedata.normalize('NFKD',s.casefold()) if c.isalnum())
def doi_key(s):return re.sub(r'^(https?://(dx\.)?doi\.org/|doi:\s*)','',s.strip(),flags=re.I).lower()
def safe_url(s):
    if not s or any(ord(c)<32 for c in s):return ''
    u=urlsplit(s)
    if u.scheme in ('http','https') and u.netloc:return s
    if u.scheme=='mailto' and u.path:return s
    if not u.scheme and not u.netloc and not s.startswith(('/', '\\')) and '..' not in u.path.split('/'):return s
    return ''
def inline(s, links=True):
    # Small Markdown subset: links, image, emphasis. Text escaped by default.
    pattern=r'(!?\[[^\]\n]+\]\([^\s)]+\)|\*\*[^*\n]+\*\*|\*[^*\n]+\*)' if links else r'(\*\*[^*\n]+\*\*|\*[^*\n]+\*)'
    out=[]
    for part in re.split(pattern,s):
        m=re.fullmatch(r'(!?)\[([^\]]+)\]\(([^)]+)\)',part)
        if links and m:
            flag,label,url=m.groups(); url=safe_url(url)
            if url and flag and not urlsplit(url).scheme:out.append(f'<img class="personal-photo" src="{E(url,quote=True)}" alt="{E(label,quote=True)}" loading="lazy">')
            elif url and not flag:out.append(f'<a href="{E(url,quote=True)}">{inline(label,False)}</a>')
            else:out.append(E(label))
        elif part.startswith('**') and part.endswith('**') and len(part)>4:out.append('<strong>'+E(part[2:-2])+'</strong>')
        elif part.startswith('*') and part.endswith('*') and len(part)>2:out.append('<em>'+E(part[1:-1])+'</em>')
        else:out.append(E(part))
    return ''.join(out)
def md(text):
    text=re.sub(r'<!--.*?-->','',text,flags=re.S)
    out=[]; para=[]; listing=False
    def flush():
        if para:out.append('<p>'+inline(' '.join(para))+'</p>');para.clear()
    for line in text.splitlines():
        if line.startswith('- '):
            flush()
            if not listing:out.append('<ul class="pubs">');listing=True
            out.append('<li>'+inline(line[2:])+'</li>');continue
        if listing:out.append('</ul>');listing=False
        if not line.strip():flush()
        elif (m:=re.match(r'^(#{1,3})\s+(.+)$',line)):
            flush(); n=len(m[1]);out.append(f'<h{n}>{inline(m[2])}</h{n}>')
        else:para.append(line.strip())
    flush()
    if listing:out.append('</ul>')
    return '\n'.join(out)
def read(name):return (ROOT/'content'/f'{name}.md').read_text(encoding='utf-8')
def load(name):return json.loads((ROOT/'data'/f'{name}.json').read_text(encoding='utf-8'))
def manual_records():
    records=[]; section=''
    for line in read('publications').splitlines():
        if line.startswith('## '):section=line[3:]
        if line.startswith('- '):
            citation=line[2:];year=re.search(r'\((20\d{2})\)',citation)
            records.append({'citation':citation,'year':year[1] if year else '', 'section':section})
    return records
def extras(manual):
    blocked={norm(x) for x in load('exclude')}
    known=[norm(x['citation']) for x in manual]
    merged=[]
    for source in ('orcid','openalex'):
        for row in load(source):
            title=row.get('title','');k=norm(title);d=doi_key(row.get('doi',''))
            if not k or k in blocked or (d and norm(d) in blocked) or any(k in v or (d and norm(d) in v) for v in known):continue
            same=next((x for x in merged if norm(x['title'])==k or (d and doi_key(x.get('doi',''))==d)),None)
            if same:
                for field,value in row.items():
                    if value and not same.get(field):same[field]=value
            else:merged.append(dict(row))
    return sorted(merged,key=lambda x:(x.get('year',''),x.get('date',''),x['title']),reverse=True)
def extra_html(row):
    title=E(row['title']); d=doi_key(row.get('doi',''))
    url=safe_url('https://doi.org/'+d if d else row.get('url',''))
    if url:title=f'<a href="{E(url,quote=True)}">{title}</a>'
    return ' · '.join(filter(None,[E(', '.join(row.get('authors',[]))),title,E(row.get('venue','')),E(row.get('year',''))]))
def list_html(items):return '<ul class="pubs">'+''.join('<li>'+s+'</li>' for s in items)+'</ul>'
def page(filename,label,body):
    nav=''.join(f'<a href="{f}.html"'+(' aria-current="page"' if f==filename else '')+f'>{E(l)}</a>' for f,l,_ in PAGES)
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{E(label)} | Benjamin Mulvey</title><link rel="stylesheet" href="style.css"></head><body>
<a class="skip" href="#main">Skip to content</a><header><a class="brand" href="index.html">Benjamin Mulvey</a><div class="subtitle">Sociology · Higher education · China studies</div><nav aria-label="Main navigation">{nav}</nav></header>
<main id="main">{body}</main><footer>Benjamin Mulvey · University of Glasgow <br><a href="mailto:benjamin.mulvey@glasgow.ac.uk">Email</a> · <a href="https://orcid.org/0000-0002-2847-6604">ORCID</a> · <a href="https://scholar.google.com/citations?user=eFkaE7sAAAAJ&amp;hl=en">Google Scholar</a></footer></body></html>'''
def build():
    if OUT.exists():shutil.rmtree(OUT)
    OUT.mkdir()
    for name in ('style.css','portrait.webp'):shutil.copy2(ROOT/name,OUT/name)
    shutil.copytree(ROOT/'photos',OUT/'photos',ignore=shutil.ignore_patterns('.gitkeep','README.md'),dirs_exist_ok=True)
    (OUT/'.nojekyll').touch()
    manual=manual_records();added=extras(manual)
    for filename,label,source in PAGES:
        body=md(read(source))
        if filename=='index':
            latest=[(r['year'],'',inline(r['citation'])) for r in manual if r['section']=='Journal articles']
            latest += [(r.get('year',''),r.get('date',''),extra_html(r)) for r in added]
            latest.sort(key=lambda x:(x[0],x[1]),reverse=True)
            body='<img class="portrait" src="portrait.webp" alt="Benjamin Mulvey holding a cup of tea">'+body+'<section class="clear"><h2>My book</h2><p><em>Mapping International Student Mobility Between Africa and China</em> (Springer, 2024)</p><h2>Recent publications</h2>'+list_html([r[2] for r in latest[:3]])+'<p><a href="publications.html">All publications →</a></p></section>'
        elif filename=='publications' and added:
            body+='<h2>Additional indexed publications</h2>'+list_html([extra_html(r) for r in added])
        (OUT/f'{filename}.html').write_text(page(filename,label,body),encoding='utf-8')
    print(f'Built {len(PAGES)} pages; {len(manual)} CV publications, {len(added)} additional indexed works.')
if __name__=='__main__':build()
