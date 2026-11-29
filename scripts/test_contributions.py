import unittest
from datetime import date, timedelta
from io import BytesIO
from unittest.mock import patch

from generate_hexagon_graph import fetch_contributions


class ContributionTests(unittest.TestCase):
    def test_incomplete_calendar_is_rejected(self):
        html = b'42 contributions in the last year <td data-date="2026-11-29" id="contribution-day-component-0-0" data-level="1">'
        with patch("urllib.request.urlopen", return_value=BytesIO(html)), \
             patch("subprocess.check_output", return_value=html.decode()), \
             self.assertRaises(ValueError):
            fetch_contributions()

    def test_retry_accepts_complete_zero_activity_calendar(self):
        start = date(2025, 1, 1)
        cells = [f'<td data-date="{start + timedelta(days=i)}" id="contribution-day-component-{i % 7}-{i // 7}" data-level="0">'
                 for i in range(365)]
        html = "0 contributions in the last year " + "".join(cells)
        with patch("urllib.request.urlopen", return_value=BytesIO(b"Unavailable")), \
             patch("subprocess.check_output", return_value=html):
            total, days = fetch_contributions()
        self.assertEqual((total, len(days)), (0, 365))

    def test_error_page_is_rejected(self):
        with patch("urllib.request.urlopen", return_value=BytesIO(b"Unavailable")), \
             patch("subprocess.check_output", return_value="Unavailable"), \
             self.assertRaises(ValueError):
            fetch_contributions()
