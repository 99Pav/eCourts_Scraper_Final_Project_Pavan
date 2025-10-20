#!/usr/bin/env python3
"""
eCourts Cause List — Offline Demo (corrected)
Run: python app.py
"""
import tkinter as tk
from tkinter import ttk, messagebox
import datetime, os, json
from ecourts_api import EcourtsAPI

BASE_DIR = os.path.dirname(__file__)
SAVE_DIR = os.path.join(BASE_DIR, "results")
os.makedirs(SAVE_DIR, exist_ok=True)

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("eCourts Cause List — Offline Demo (corrected)")
        self.geometry("880x600")

        # maps used by UI: display_value -> code
        self.state_map = {}
        self.dist_map = {}
        self.complex_map = {}
        self.court_map = {}

        self.api = EcourtsAPI(simulated=True)
        self._build_ui()

    def _build_ui(self):
        frm = ttk.Frame(self, padding=12)
        frm.pack(fill=tk.BOTH, expand=True)

        ttk.Label(frm, text="OFFLINE SIMULATION MODE — Corrected").grid(row=0, column=0, sticky=tk.W, pady=(0,8))

        ttk.Label(frm, text="eCourts base URL:").grid(row=1, column=0, sticky=tk.W)
        self.baseurl_var = tk.StringVar(value=self.api.base_url)
        ttk.Entry(frm, textvariable=self.baseurl_var, width=70, state="disabled").grid(row=1, column=1, columnspan=3, sticky=tk.W)

        ttk.Button(frm, text="Load States (Simulated)", command=self.load_states).grid(row=2, column=0, sticky=tk.W)
        self.state_cb = ttk.Combobox(frm, state="readonly", width=46)
        self.state_cb.grid(row=2, column=1, sticky=tk.W)

        ttk.Button(frm, text="Load Districts (Simulated)", command=self.load_districts).grid(row=2, column=2, sticky=tk.W)
        self.dist_cb = ttk.Combobox(frm, state="readonly", width=34)
        self.dist_cb.grid(row=2, column=3, sticky=tk.W)

        ttk.Button(frm, text="Load Court Complexes (Simulated)", command=self.load_complexes).grid(row=3, column=0, sticky=tk.W)
        self.complex_cb = ttk.Combobox(frm, state="readonly", width=46)
        self.complex_cb.grid(row=3, column=1, sticky=tk.W)

        ttk.Button(frm, text="Load Courts (Simulated)", command=self.load_courts).grid(row=3, column=2, sticky=tk.W)
        self.court_cb = ttk.Combobox(frm, state="readonly", width=34)
        self.court_cb.grid(row=3, column=3, sticky=tk.W)

        ttk.Label(frm, text="Cause list date (dd-mm-yyyy):").grid(row=4, column=0, sticky=tk.W, pady=(8,0))
        self.date_var = tk.StringVar(value=datetime.date.today().strftime("%d-%m-%Y"))
        ttk.Entry(frm, textvariable=self.date_var, width=20).grid(row=4, column=1, sticky=tk.W, pady=(8,0))

        ttk.Button(frm, text="Fetch Civil Cause List (Simulated)", command=lambda: self.fetch_causelist('civ')).grid(row=5, column=0, pady=10)
        ttk.Button(frm, text="Fetch Criminal Cause List (Simulated)", command=lambda: self.fetch_causelist('cri')).grid(row=5, column=1, pady=10)
        ttk.Button(frm, text="Download Entire Cause List (Simulated)", command=self.download_entire_causelist).grid(row=5, column=2, columnspan=2, sticky=tk.W, pady=10)

        ttk.Separator(frm, orient='horizontal').grid(row=6, column=0, columnspan=4, sticky='ew', pady=8)

        ttk.Label(frm, text="Check a case (CNR or Type/Number/Year):").grid(row=7, column=0, sticky=tk.W)
        self.case_entry = ttk.Entry(frm, width=60)
        self.case_entry.grid(row=7, column=1, columnspan=2, sticky=tk.W)
        ttk.Button(frm, text="Check Today/Tomorrow", command=self.check_case_listing).grid(row=7, column=3, sticky=tk.W)

        ttk.Label(frm, text="Console / Logs:").grid(row=8, column=0, sticky=tk.W, pady=(8,0))
        self.console = tk.Text(frm, height=14, wrap=tk.WORD)
        self.console.grid(row=9, column=0, columnspan=4, sticky="nsew")
        frm.rowconfigure(9, weight=1); frm.columnconfigure(3, weight=1)

        self.log("Ready. Click 'Load States (Simulated)' to populate dropdowns.")

    def log(self, *args):
        self.console.insert(tk.END, " ".join(map(str, args)) + "\n")
        self.console.see(tk.END)

    def load_states(self):
        try:
            states = self.api.get_states()
            if not states:
                messagebox.showwarning("No data", "No states returned from simulated API.")
                return
            # build display->code mapping
            self.state_map = {f"{s['name']} ({s['code']})": s['code'] for s in states}
            vals = list(self.state_map.keys())
            self.state_cb['values'] = vals
            self.state_cb.update_idletasks()
            self.log("Loaded states:", len(vals))
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def load_districts(self):
        sel = self.state_cb.get()
        if not sel:
            messagebox.showwarning("Select", "Please select a state first.")
            return
        state_code = self.state_map[sel]
        districts = self.api.get_districts(state_code)
        self.dist_map = {f"{d['name']} ({d['code']})": d['code'] for d in districts}
        vals = list(self.dist_map.keys())
        self.dist_cb['values'] = vals
        self.dist_cb.update_idletasks()
        self.log("Loaded districts:", len(vals))

    def load_complexes(self):
        sel = self.dist_cb.get()
        if not sel:
            messagebox.showwarning("Select", "Please select a district first.")
            return
        dist_code = self.dist_map[sel]
        complexes = self.api.get_complexes(dist_code)
        # IMPORTANT: complex codes must be unique and used as keys for get_courts()
        self.complex_map = {f"{c['name']} ({c['code']})": c['code'] for c in complexes}
        vals = list(self.complex_map.keys())
        self.complex_cb['values'] = vals
        self.complex_cb.update_idletasks()
        self.log("Loaded court complexes:", len(vals))

    def load_courts(self):
        sel = self.complex_cb.get()
        if not sel:
            messagebox.showwarning("Select", "Please select a court complex first.")
            return
        comp_code = self.complex_map[sel]      # this is the exact complex_code we must pass to get_courts()
        courts = self.api.get_courts(comp_code)
        # Build display->code map for courts
        self.court_map = {f"{c['name']} ({c['code']})": c['code'] for c in courts}
        vals = list(self.court_map.keys())
        self.court_cb['values'] = vals
        self.court_cb.update_idletasks()
        self.log("Loaded courts:", len(vals))

    def fetch_causelist(self, mode):
        court_display = self.court_cb.get()
        if not court_display:
            messagebox.showwarning("Select", "Please select a court.")
            return
        court_code = self.court_map[court_display]
        date = self.date_var.get().strip().replace('-', '')
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        fname = os.path.join(SAVE_DIR, f"sim_causelist_{court_code}_{date}_{mode}_{timestamp}.html")
        html = self.api.generate_sample_causelist_html(court_code, date, mode)
        with open(fname, 'w', encoding='utf-8') as f:
            f.write(html)
        self.log("Simulated cause list saved to", fname)
        messagebox.showinfo("Done", f"Simulated cause list saved to {fname}")

    def download_entire_causelist(self):
        sel = self.complex_cb.get()
        if not sel:
            messagebox.showwarning("Select", "Select a court complex first.")
            return
        comp_code = self.complex_map[sel]
        date = self.date_var.get().strip().replace('-', '')
        courts = self.api.get_courts(comp_code)
        results = []
        for c in courts:
            html = self.api.generate_sample_causelist_html(c['code'], date, 'civ')
            fname = os.path.join(SAVE_DIR, f"sim_causelist_{c['code']}_{date}.html")
            with open(fname, 'w', encoding='utf-8') as f:
                f.write(html)
            results.append({"court_code": c['code'], "court_name": c['name'], "file": fname})
            self.log("Saved", c['name'])
        jfile = os.path.join(SAVE_DIR, f"sim_entire_causelist_{comp_code}_{date}.json")
        with open(jfile, 'w', encoding='utf-8') as jf:
            json.dump(results, jf, ensure_ascii=False, indent=2)
        messagebox.showinfo("Done", f"Downloaded {len(results)} simulated cause lists. JSON saved at {jfile}")

    def check_case_listing(self):
        query = self.case_entry.get().strip()
        if not query:
            messagebox.showwarning("Enter Case", "Please enter a CNR or CaseType/Number/Year")
            return
        today = datetime.date.today().strftime("%d%m%Y")
        tomorrow = (datetime.date.today() + datetime.timedelta(days=1)).strftime("%d%m%Y")
        matches = []
        for fname in os.listdir(SAVE_DIR):
            if fname.endswith('.html') and (today in fname or tomorrow in fname):
                fpath = os.path.join(SAVE_DIR, fname)
                txt = open(fpath, 'r', encoding='utf-8', errors='ignore').read()
                if query.lower() in txt.lower():
                    start = max(0, txt.lower().index(query.lower()) - 80)
                    snippet = txt[start:start+300].replace('\n',' ')
                    matches.append({"file": fpath, "snippet": snippet})
        if matches:
            out = {"query": query, "matches": matches}
            of = os.path.join(SAVE_DIR, f"sim_case_check_{query.replace(' ','_')}.json")
            with open(of, 'w', encoding='utf-8') as jf:
                json.dump(out, jf, ensure_ascii=False, indent=2)
            self.log("Found matches; saved to", of)
            messagebox.showinfo("Found", f"Found {len(matches)} matches; saved to {of}")
        else:
            self.log("No matches found for", query)
            messagebox.showinfo("Not found", "No matches found in simulated cause lists.")

if __name__ == '__main__':
    App().mainloop()
