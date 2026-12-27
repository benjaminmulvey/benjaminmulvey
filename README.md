# Benjamin Mulvey — academic website

Updated from the CV dated 27 December 2026. The existing portrait, introduction, colours, typography, personal text, ORCID and Google Scholar links are retained. Added 28 published works (1 book, 22 journal articles, 5 chapters), 21 media contributions, 24 invited talks, 9 grants/fellowships, teaching, leadership and academic service. The private master CV and manuscripts in preparation/under review are not included. The Nature article now has its publisher link.

## Replace your existing GitHub website

**Use the same repository and existing domain — do not create a new repository.** First download or copy your current repository as a backup, especially if you have made edits online or added photos since the original files were supplied. This update is based on your saved original website, not a live repository checkout.

1. Download and extract the ZIP. The files inside the extracted folder are the repository files (do not upload the ZIP itself or an extra enclosing folder).
2. In your GitHub repository, open the **Code** tab on the default branch (main), choose **Add file → Upload files**, and drag in the extracted regular files and folders, including content/, data/, tests/, photos/ and the generated HTML files. Overwrite matching old files, commit the changes. Preserve any existing photos and your custom domain settings.
3. The hidden .github directory may be skipped by the web uploader. In the repository, navigate to .github/workflows/publications.yml, click the pencil icon, replace the entire old file with the updated file from the ZIP, and commit. If it doesn't exist, use Add file → Create new file, name it exactly .github/workflows/publications.yml and paste the updated workflow. Ensure you have only one active workflow that deploys Pages. The new workflow replaces the original one. You can delete the obsolete recent.html.txt file; it is no longer used.
4. Open **Settings → Pages → Build and deployment → Source** and select **GitHub Actions** (not Deploy from a branch). This is important: repository HTML files are a local preview snapshot; updates to Markdown are built and published by the workflow.
5. Go to **Actions**, choose **Build website and refresh publications**, and select **Run workflow** on main. Open the run to confirm the build and deploy jobs complete. Visit your existing site URL in Settings → Pages. If you already configured a custom domain, keep it in Settings → Pages and retain your DNS records.

If you prefer GitHub Desktop: clone your existing repository, copy the extracted files into the cloned repository, including hidden .github/workflows/publications.yml, commit and push. Do not delete the clone's .git folder, your photos, or domain configuration.

## Edit your introduction (no HTML required)

1. In your repository open **content/bio.md**.
2. Click the pencil icon, change the existing prose to your own, and click **Commit changes**.
3. GitHub Actions rebuilds the website automatically on pushes to main. Wait until the workflow succeeds and refresh your live homepage. Leave the heading, or change it if you like. Do not edit index.html; it is a generated preview.

| File | What it controls |
| --- | --- |
| content/bio.md | Home page introduction |
| content/research.md | Research themes and grants |
| content/publications.md | Curated publication citations |
| content/teaching.md | Teaching and leadership |
| content/talks.md | Invited talks and seminars |
| content/media.md | Press, podcasts and public writing |
| content/service.md | Editorships, reviewing and other service |
| content/personal.md | Personal text and photos |
| content/contact.md | Contact and profile links |

Markdown supports paragraphs separated by blank lines, headings (# and ##), bold (**text**), italic (*text*), bullets (- text), links ([link text](https://example.com)), and local images (![description](photos/football.jpg)). Create a PR or edit on main. Preserve headings and bullets on the publications page for the automatic deduplication and homepage logic.

### Add photographs
Upload a photograph to the photos/ folder, then edit content/personal.md and add e.g.:
```markdown
![Playing football in China](photos/football.jpg)

Football in China.
```
For a family picture, confirm everyone pictured is comfortable with public access, especially children. No new personal photographs were imported. If you have already added photos to the live repository, keep the files and re-add their Markdown references.

## Automatic daily publication updates

The workflow runs at 05:23 UTC each day and when manually triggered. It pulls indexed publications associated with your exact ORCID (0000-0002-2847-6604) and the matching OpenAlex author, excluding preprints and repository-only OpenAlex records, then merges new titles and DOIs with your manually maintained list. The homepage shows three recent publications. The curated CV list will never be overwritten.

In Settings → Secrets and variables → Actions, add your existing or new **repository secrets**:
- OPENALEX_API_KEY: use your existing key, or obtain a free key at https://openalex.org.
- ORCID_ACCESS_TOKEN: a public read token, OR alternatively ORCID_CLIENT_ID and ORCID_CLIENT_SECRET from https://orcid.org/developer-tools. Instructions: https://info.orcid.org/ufaqs/how-do-i-get-read-public-access-token/ . The script also tries public access without a token, but a token may be required by ORCID.

If OpenAlex does not link your ORCID, set the verified author ID (e.g. A123456789) as a repository variable OPENALEX_AUTHOR_ID. Do not guess an ID. Never paste API keys into content files or chat.

A failed source fetch produces a warning and retains its last cached records. The site can still publish your manual content. The workflow saves changed caches back to main; repository rules must allow the Actions token to push those changes. Keep the default branch named main or update the workflow push branch. GitHub can delay scheduled runs or disable them after prolonged inactivity; re-enable from Actions as needed. Publication metadata can be delayed, incomplete or incorrectly attributed. Review the first indexed results and add any mistaken publication DOI or exact title to data/exclude.json, for example:
```json
["10.1234/example", "Title to exclude"]
```
This affects automatic additions only. Remove unwanted manual citations directly from content/publications.md. Automatic results are drawn from public indexed metadata, not unpublished CV manuscripts; the source filters are not a guarantee against misclassification. Check new additions promptly.

## Preview locally
The included HTML files are a ready-to-view snapshot: open index.html in your browser. For a preview after editing Markdown, Python 3.10+ is sufficient:
```
python -m unittest discover -s tests -v
python build.py
python -m http.server 8000 --directory _site
```
Open http://localhost:8000. Generated files are in _site. GitHub publishes only that directory, not Markdown source, scripts, or caches.

## Design and verification
Original portrait and CSS retained, with small accessibility/mobile additions. The source and offline build tests were run; live APIs and GitHub deployment require your credentials/settings and were not tested. The media URLs are taken from your CV with the Nature publisher URL added, not a guarantee that every external link remains accessible.
