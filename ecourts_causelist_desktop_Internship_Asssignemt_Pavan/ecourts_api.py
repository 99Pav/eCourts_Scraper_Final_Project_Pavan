"""
ecourts_api.py - corrected simulated backend
This file guarantees complex codes are the keys used to fetch courts.
"""
import datetime

class EcourtsAPI:
    def __init__(self, base_url="https://services.ecourts.gov.in/ecourtindia_v6/", simulated=True):
        self.base_url = base_url
        self.simulated = simulated

        # Simple list of states (display + code)
        self._states = [
            {"code": "01", "name": "Andhra Pradesh"},
            {"code": "11", "name": "Karnataka"},
            {"code": "12", "name": "Kerala"},
            {"code": "14", "name": "Maharashtra"},
            {"code": "23", "name": "Tamil Nadu"},
            {"code": "24", "name": "Telangana"},
            {"code": "26", "name": "Uttar Pradesh"},
            {"code": "28", "name": "West Bengal"},
            {"code": "32", "name": "Delhi"}
        ]

        # Districts per state_code
        self._districts = {
            "01": [{"code": "0101", "name": "Visakhapatnam"}],
            "11": [{"code": "1101", "name": "Bengaluru"}],
            "12": [{"code": "1201", "name": "Kochi"}],
            "14": [{"code": "1401", "name": "Mumbai"}],
            "23": [{"code": "2301", "name": "Chennai"}],
            "24": [{"code": "2401", "name": "Hyderabad"}],
            "26": [{"code": "2601", "name": "Lucknow"}],
            "28": [{"code": "2801", "name": "Kolkata"}],
            "32": [{"code": "3201", "name": "New Delhi"}]
        }

        # Complexes: key = district_code -> list of complexes
        # Guarantee complex codes are unique strings we can use later to fetch courts
        self._complexes = {}
        for state_code, districts in self._districts.items():
            for dist in districts:
                comp_code = f"C{dist['code']}"          # example: C0101
                comp_name = f"{dist['name']} Court Complex"
                self._complexes[dist['code']] = [{"code": comp_code, "name": comp_name}]

        # Courts: key = complex_code -> list of courts
        self._courts = {}
        for dist_code, comps in self._complexes.items():
            for comp in comps:
                comp_code = comp['code']
                # create 2 court entries per complex
                self._courts[comp_code] = [
                    {"code": f"{comp_code}_CRT_1", "name": f"{comp['name']} - Court 1"},
                    {"code": f"{comp_code}_CRT_2", "name": f"{comp['name']} - Court 2"}
                ]

    def get_states(self):
        return self._states

    def get_districts(self, state_code):
        return self._districts.get(state_code, [])

    def get_complexes(self, district_code):
        # returns complexes for this district_code (key must be district_code)
        return self._complexes.get(district_code, [])

    def get_courts(self, complex_code):
        # Expect complex_code like 'C0101'
        return self._courts.get(complex_code, [])

    def generate_sample_causelist_html(self, court_code, date_str, mode='civ'):
        date_display = datetime.datetime.now().strftime("%d-%m-%Y")
        rows = []
        for i in range(1,7):
            cnr = f"CNR{court_code[-6:]}{i:04d}{date_str[-4:]}"
            rows.append(f"<tr><td>{i}</td><td>{cnr}</td><td>Petitioner {i}</td><td>Respondent {i}</td><td>{court_code}</td></tr>")
        rows_html = "\n".join(rows)
        html = f"""<!doctype html>
<html>
<head><meta charset='utf-8'><title>Simulated Cause List - {court_code} - {date_display}</title></head>
<body>
<h1>Simulated Cause List - {court_code}</h1>
<p>Date: {date_display}</p>
<table border='1' cellpadding='6' cellspacing='0'>
<thead><tr><th>Serial No.</th><th>CNR / Case No.</th><th>Petitioner</th><th>Respondent</th><th>Court</th></tr></thead>
<tbody>
{rows_html}
</tbody>
</table>
</body>
</html>"""
        return html
