import json, os, re, html, urllib.request, unicodedata
from pathlib import Path
ORCID='0000-0002-2847-6604'
def get(url):
 with urllib.request.urlopen(urllib.request.Request(url,headers={'Accept':'application/json','User-Agent':'Benjamin academic site'}),timeout=45) as r:return json.load(r)
def norm(s):return ''.join(c for c in unicodedata.normalize('NFKD',s.lower()) if c.isalnum())
rows=[]
for group in get(f'https://pub.orcid.org/v3.0/{ORCID}/works')['group']:
 for w in group['work-summary'][:1]:
  if w.get('type') not in ['journal-article','book','book-chapter','edited-book','review']:continue
  title=w['title']['title']['value']; year=((w.get('publication-date') or {}).get('year') or {}).get('value',''); venue=(w.get('journal-title') or {}).get('value',''); doi=next((x['external-id-value'] for x in w.get('external-ids',{}).get('external-id',[]) if x['external-id-type']=='doi'),'');rows.append((title,year,venue,doi,''))
key=os.getenv('OPENALEX_API_KEY','')
if key:
 from urllib.parse import urlencode
 cursor='*'
 while cursor:
  data=get('https://api.openalex.org/works?'+urlencode({'filter':f'author.orcid:https://orcid.org/{ORCID}','api_key':key,'per_page':100,'cursor':cursor}))
  for w in data['results']:
   if w.get('type') not in ['article','book','book-chapter','review']:continue
   rows.append((w['display_name'],str(w.get('publication_year') or ''),((w.get('primary_location') or {}).get('source') or {}).get('display_name',''),(w.get('doi') or '').removeprefix('https://doi.org/'),', '.join(a['author']['display_name'] for a in w.get('authorships',[]))))
  cursor=data['meta'].get('next_cursor') if data['results'] else None
else: raise RuntimeError('Set OPENALEX_API_KEY repository secret before running sync')
p=Path('publications.html'); s=p.read_text(); base=s.split('<!-- SYNC_START -->')[0]; known=norm(html.unescape(re.sub('<[^>]+>','',base))); seen=set(); additions=[]
for title,year,venue,doi,authors in sorted(rows,key=lambda x:x[1],reverse=True):
 k=norm(title); dk=doi.lower();
 if not k or k in known or k in seen or (dk and (dk in seen or norm(dk) in known)):continue
 seen.add(k); seen.add(dk) if dk else None
 label=html.escape(title); label=f'<a href="https://doi.org/{html.escape(doi,quote=True)}">{label}</a>' if doi else label
 additions.append((year,'<li>'+html.escape(authors+' — ' if authors else '')+label+' '+html.escape(' · '.join(filter(None,[year,venue])))+'</li>'))
block='<h2>Additional indexed publications</h2><ul class="pubs">'+''.join(x[1] for x in additions)+'</ul>' if additions else ''
p.write_text(re.sub(r'<!-- SYNC_START -->.*?<!-- SYNC_END -->',lambda m:'<!-- SYNC_START -->'+block+'<!-- SYNC_END -->',s,flags=re.S))
# Update homepage only for newly indexed works dated at least 2026.
h=Path('index.html'); text=h.read_text(); recent=[x[1] for x in additions if x[0]>='2026'][:3]; original=Path('recent.html.txt').read_text(); h.write_text(re.sub(r'<!-- RECENT_START -->.*?<!-- RECENT_END -->',lambda m:'<!-- RECENT_START -->'+('<ul class="pubs">'+''.join(recent)+'</ul>' if recent else '')+original+'<!-- RECENT_END -->',text,flags=re.S))
