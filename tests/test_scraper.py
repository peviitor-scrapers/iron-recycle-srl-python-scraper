"""Offline tests for the IRON RECYCLE scraper (no network access)."""

import json
import sys
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import scraper  # noqa: E402

ANOFM_ROW = {
    "id": 3448931,
    "created_at": "2026-11-16 17:28:20",
    "job_expiry_date": "2027-08-31",
    "employer_tax_code": "24182945",
    "occupation": "MASINIST LA MASINI PENTRU TERASAMENTE (IFRONIST)",
    "address_locality_name": "Hunedoara > PESTISU MIC > ALMASU MIC",
    "work_regime_id": 1,
    "contact_name": "Persoană Fizică",
}

POSTING = {
    "@context": "https://schema.org", "@type": "JobPosting",
    "title": "Conducător Auto Transport Rutier De Mărfuri",
    "datePosted": "2026-11-25T23:48:43+02:00",
    "validThrough": "2026-12-25T23:59:59+02:00",
    "hiringOrganization": {"@type": "Organization", "name": "IRON RECYCLE SRL"},
    "jobLocation": {"@type": "Place", "address": {
        "@type": "PostalAddress", "addressLocality": "Almasu Mic",
        "addressRegion": "Hunedoara"}},
}
PAGE = ("<html><head><script type=\"application/ld+json\">"
        + json.dumps(POSTING, ensure_ascii=False)
        + "</script></head><body>...</body></html>")


class TestHelpers(unittest.TestCase):
    def test_clean_location(self):
        self.assertEqual(scraper.clean_location(
            "Hunedoara > PESTISU MIC > ALMASU MIC"), "Almașu Mic")
        self.assertEqual(scraper.clean_location("Almasu Mic"), "Almașu Mic")

    def test_freshness_excludes_old_anofm_rows(self):
        today = date(2026, 11, 29)
        self.assertTrue(scraper.is_fresh(date(2026, 11, 16), today))
        self.assertFalse(scraper.is_fresh(date(2025, 7, 8), today))
        self.assertTrue(scraper.not_expired(date(2026, 12, 25), today))
        self.assertFalse(scraper.not_expired(date(2026, 11, 1), today))

    def test_same_company_normalized(self):
        self.assertTrue(scraper.same_company(scraper.parse_job_posting(PAGE)))
        other = PAGE.replace("IRON RECYCLE SRL", "ALTĂ FIRMĂ SRL")
        self.assertFalse(scraper.same_company(scraper.parse_job_posting(other)))

    def test_workmode_onsite(self):
        self.assertEqual(scraper.WORKMODE_BY_REGIME.get(1), "on-site")


class TestAnofm(unittest.TestCase):
    def test_build_job_without_personal_data(self):
        row = ANOFM_ROW
        job = {
            "url": scraper.JOB_URL + str(row["id"]),
            "title": row["occupation"], "company": scraper.COMPANY,
            "cif": scraper.CIF,
            "location": [scraper.clean_location(row["address_locality_name"])],
            "date": "2026-11-29T08:00:00Z", "status": "scraped",
            "workmode": scraper.WORKMODE_BY_REGIME[row["work_regime_id"]],
        }
        self.assertEqual(job["url"],
                         "https://mediere.anofm.ro/app/module/mediere/job/3448931")
        self.assertEqual(job["location"], ["Almașu Mic"])
        self.assertNotIn("Persoană Fizică", repr(job))


class TestSite(unittest.TestCase):
    def test_job_from_json_ld(self):
        posting = scraper.parse_job_posting(PAGE)
        self.assertEqual(posting["title"],
                         "Conducător Auto Transport Rutier De Mărfuri")
        self.assertTrue(scraper.is_fresh(scraper.parse_day(posting["datePosted"]),
                                         date(2026, 11, 29)))
        self.assertTrue(scraper.not_expired(scraper.parse_day(posting["validThrough"]),
                                            date(2026, 11, 29)))


if __name__ == "__main__":
    unittest.main()
