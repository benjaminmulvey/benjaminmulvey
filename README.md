# Benjamin Mulvey academic website
Open index.html locally to preview. Edit the HTML pages directly; style.css controls appearance. Replace the Personal page placeholders with your own image files and captions. No family or football photos have been imported.

## Publish
Create a public GitHub repository, upload all files (including hidden .github directory), and choose Settings > Pages > Source: GitHub Actions. Create an OpenAlex API key and save it as repository Actions secret OPENALEX_API_KEY. Run Refresh publications from Actions. The workflow refreshes ORCID and OpenAlex daily and deploys the site. The CV list remains intact; additional indexed records are appended, with approximate title/DOI deduplication. Review indexed results for duplicates and misattribution. Live API and deployment have not been tested. For custom domain, configure Settings > Pages > Custom domain and DNS at your registrar. Do not upload the private master CV. 
