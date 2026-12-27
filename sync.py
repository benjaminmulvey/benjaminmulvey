"""Fetch the exact ORCID record and OpenAlex author. Never search by name."""
import json, os, re, sys, time
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.parse import urlencode
from urllib.error import HTTPError

ROOT = Path(__file__).resolve().parent
ORCID = '0000-0002-2847-6604'

def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))

def request(url, params=None, headers=None, form=None):
    if params:
        url += '?' + urlencode(params)
    for attempt in range(3):
        try:
            req = Request(url, data=urlencode(form).encode() if form else None,
                          headers={'Accept': 'application/json', 'User-Agent': 'academic-site-sync/1.0', **(headers or {})})
            with urlopen(req, timeout=35) as res:
                return json.load(res)
        except HTTPError as e:
            if e.code not in (429, 500, 502, 503, 504) or attempt == 2:
                raise RuntimeError(f"API HTTP {e.code}") from None
        except (OSError, ValueError):
            if attempt == 2:
                raise RuntimeError("API request failed") from None
        time.sleep(2 ** attempt)

def value(obj):
    return (obj or {}).get('value') or ''

def normalize_doi(doi):
    return re.sub(r'^(https?://(dx\.)?doi\.org/|doi:\s*)', '', (doi or '').strip(), flags=re.I).lower()

def fetch_orcid(orcid):
    token = os.environ.get('ORCID_ACCESS_TOKEN')
    if not token:
        cid, secret = os.environ.get('ORCID_CLIENT_ID'), os.environ.get('ORCID_CLIENT_SECRET')
        if cid and secret:
            token = request('https://orcid.org/oauth/token', form={'client_id':cid,'client_secret':secret,'grant_type':'client_credentials','scope':'/read-public'})['access_token']
    headers = {'Accept':'application/vnd.orcid+json'}
    if token: headers['Authorization'] = f'Bearer {token}'
    response = request(f'https://pub.orcid.org/v3.0/{orcid}/works',
                       headers=headers)
    results = []
    for group in response['group']:
        summaries = [w for w in group.get('work-summary', []) if w.get('type') in ('journal-article','book','book-chapter','edited-book','review','journal-issue')]
        if not summaries:
            continue
        w = max(summaries, key=lambda x: int(x.get('display-index') or 0))
        ids = (w.get('external-ids') or {}).get('external-id') or []
        doi = next((normalize_doi(i.get('external-id-value')) for i in ids if i.get('external-id-type') == 'doi' and i.get('external-id-relationship') == 'self'), '')
        title = value((w.get('title') or {}).get('title'))
        date = w.get('publication-date') or {}
        year = value(date.get('year'))
        if title and year and year.isdigit():
            results.append({'title':title, 'year':year, 'date': '-'.join([year,value(date.get('month')).zfill(2),value(date.get('day')).zfill(2)]), 'doi':doi, 'url':value(w.get('url')), 'venue':value(w.get('journal-title')), 'authors':[], 'type':w.get('type') or '', 'source':'ORCID'})
    return results

def fetch_openalex(orcid, author_id=''):
    params = {}
    if os.environ.get('OPENALEX_API_KEY'):
        params['api_key'] = os.environ['OPENALEX_API_KEY']
    if not author_id:
        authors = request('https://api.openalex.org/authors', {**params, 'filter':f'orcid:https://orcid.org/{orcid}'})
        matches = authors.get('results', [])
        if not matches:
            print('No OpenAlex author linked to this ORCID; using ORCID records.')
            raise RuntimeError('No OpenAlex author linked to this ORCID.')
        if len(matches) != 1:
            raise RuntimeError('Multiple OpenAlex authors found. Set verified OPENALEX_AUTHOR_ID repository variable.')
        author_id = matches[0]['id']
    author_id = author_id.rsplit('/', 1)[-1]
    if not re.fullmatch(r'A\d+', author_id):
        raise RuntimeError('OpenAlex author ID must be A followed by digits.')
    results, cursor = [], '*'
    while cursor:
        data = request('https://api.openalex.org/works', {**params,'filter':f'author.id:{author_id},is_retracted:false','per_page':100,'cursor':cursor,'select':'title,display_name,doi,publication_year,publication_date,type,authorships,primary_location,id'})
        for w in data['results']:
            if w.get('type') not in ('article','book','book-chapter','review','editorial') or not w.get('publication_year'):
                continue
            loc = w.get('primary_location') or {}
            if (loc.get('source') or {}).get('type') == 'repository':
                continue
            title = w.get('title') or w.get('display_name')
            if title:
                results.append({'title':title,'year':str(w.get('publication_year') or ''),'date':w.get('publication_date') or '','doi':normalize_doi(w.get('doi')),'url':loc.get('landing_page_url') or w.get('id') or '', 'venue':(loc.get('source') or {}).get('display_name') or '', 'authors':[a['author']['display_name'] for a in w.get('authorships',[]) if (a.get('author') or {}).get('display_name')], 'type':w.get('type') or '', 'source':'OpenAlex'})
        cursor = (data.get('meta') or {}).get('next_cursor')
        if not data.get('results'):
            break
    return results

def main():
    for name, fetch in [('orcid',lambda:fetch_orcid(ORCID)),('openalex',lambda:fetch_openalex(ORCID,os.environ.get('OPENALEX_AUTHOR_ID','')))]:
        try:
            items=fetch()
            items.sort(key=lambda w:(w['year'],w['title'],w['doi']))
            path=ROOT/'data'/f'{name}.json'
            # A transient empty result must not erase a populated cache.
            if not items and read_json(path):
                raise RuntimeError('Empty result; retained previous cache for review.')
            path.write_text(json.dumps(items,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
            print(f'Retrieved {len(items)} {name} records.')
        except Exception as exc:
            # Never log request URLs or credentials.
            message = str(exc) if isinstance(exc,RuntimeError) else type(exc).__name__
            print(f'::warning::{name} sync failed ({message}); using previous cache. Check API credentials and author ID.')
if __name__=='__main__':main()
