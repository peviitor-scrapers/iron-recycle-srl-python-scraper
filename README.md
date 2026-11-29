# IRON RECYCLE SRL — scraper peviitor.ro

CIF **24182945**, surse publice: ANOFM (`mediere.anofm.ro`, filtrat după CIF) și
9to5.ro (`/wp-json/wp/v2/job-listings?search=IRON%20RECYCLE`, cu JSON-LD
`JobPosting` de pe fiecare pagină).

La 29.11.2026 ANOFM are 4 anunțe pentru CIF, dar două sunt vechi (08.07.2025,
> 180 zile) și sunt excluse; rămân 2 anunțe proaspete. 9to5.ro are 2 anunțe
`status-publish` (25.11.2026) și 3 expirate. Toate erau absente din peviitor.
Există runner general ANOFM, dar nu există runner general 9to5.ro; de aceea
scraperul dedicat acoperă ambele surse.

## Rulare

```bash
python -m unittest discover -s tests -v
python scraper.py          # dry run
python scraper.py --upload # upload în API-ul peviitor
```

Scraperul verifică prospețimea (<= 180 zile), expirarea, compania din JSON-LD
și URL-urile deja încărcate pe CIF (anti-dublare). Nu citește date de contact
personale din ANOFM.
