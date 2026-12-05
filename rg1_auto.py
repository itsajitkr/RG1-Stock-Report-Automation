# ============================================================
#  RG1 Stock Trial - EK BUTTON WALI AUTO REPORT SCRIPT
#  (Recording-replay version)
#
#  Ye script record_steps.py se bani steps.json ko bilkul
#  waisi hi chalayegi - wahi clicks, wahi jagah, wahi speed.
#  Beech-beech mein khud bharegi:
#   - ERP ka User Name / Password (setup_login.py wala login,
#     jo sirf tumhare laptop par band karke rakha hai)
#   - Month (jaise November ke liye 11) - ERP khud dates
#     select kar leta hai: mahine ki 1 tarikh se aaj tak
#   - Report file ka naam: RG1_<aaj-ki-date>
#  Aakhir mein Excel se copy hua data jaanch kar seedha
#  "auto pasting" Google Sheet mein paste kar degi
#  (purani list hatakar nayi list).
#
#  Roz ka kaam bas itna hai: RG1_Report_Chalao.bat par
#  double-click.
#
#  Ek-ek baar ye setup karne hain (sirf pehli baar):
#       pip install -r requirements.txt
#       python setup_login.py     (ERP login save karne ke liye)
#       python record_steps.py    (steps record karne ke liye)
#       Code.gs sheet me lagana   (README me steps hain)
#
#  Script rokni ho to mouse ko screen ke upar-left kone me
#  le jao - script turant ruk jayegi (safety switch).
# ============================================================
import base64
import csv
import io
import json
import os
import subprocess
import time
import urllib.request
from datetime import date

BASE = os.path.dirname(os.path.abspath(__file__))
RDP_FILE = os.path.join(BASE, "connect_erp.rdp")
STEPS_FILE = os.path.join(BASE, "steps.json")
LOGIN_FILE = os.path.join(BASE, "login.dat")
CONFIG_FILE = os.path.join(BASE, "paste_config.txt")
BACKUP_FILE = os.path.join(BASE, "rg1_last_data.tsv")
SHOT_DIR = os.path.join(BASE, "screenshots")

# RDP khulne aur Remote App panel aane ka wait (seconds).
# Agar tumhara connection slow hai to is number ko badha dena.
WAIT_AFTER_CONNECT = 30

# Saare steps khatm hone ke baad extra wait (seconds)
WAIT_AFTER_STEPS = 5

# Excel se copy hua data laptop ke clipboard tak aane ka wait
WAIT_CLIPBOARD = 4


def report_month():
    """Sirf current month ka number, jaise November ke liye '11'.
    ERP khud dates select kar leta hai: mahine ki 1 tarikh se aaj tak."""
    today = date.today()
    return str(today.month), today.replace(day=1), today


def load_login():
    """login.dat se band kiya hua login kholo (sirf isi laptop par khulta hai)."""
    if not os.path.exists(LOGIN_FILE):
        return None
    from dpapi import unprotect
    raw = open(LOGIN_FILE, encoding="ascii").read().strip()
    data = json.loads(unprotect(base64.b64decode(raw)).decode("utf-8"))
    return data


def open_remote_desktop():
    print("Remote Desktop khol raha hoon (adinath.workonline.cloud:13586)...")
    subprocess.Popen(["mstsc", RDP_FILE])


def save_shot(name):
    try:
        import pyautogui
        os.makedirs(SHOT_DIR, exist_ok=True)
        pyautogui.screenshot(os.path.join(SHOT_DIR, name))
    except Exception:
        pass


def replay_steps(month, login, file_name):
    import pyautogui
    pyautogui.FAILSAFE = True  # mouse upar-left kone = script STOP

    if not os.path.exists(STEPS_FILE):
        print("\n!! steps.json nahi mili !!")
        print("Pehle ek baar record_steps.py chalao aur steps record karo,")
        print("phir steps.json ko isi folder me rakho.")
        return False

    with open(STEPS_FILE, encoding="utf-8") as f:
        steps = json.load(f)

    needs_login = any(s["type"] in ("type_username", "type_password") for s in steps)
    if needs_login and login is None:
        print("\n!! login.dat nahi mili !!")
        print("Pehle ek baar setup_login.py chalao - ERP login wahi save hoga.")
        return False

    print(f"\n{len(steps)} steps chal rahe hain... haath mat lagana, dekhte raho.")
    for i, s in enumerate(steps, 1):
        # Har step se pehle utna hi wait jitna recording ke time
        # liya tha (kam se kam 0.5 sec, zyada se zyada 60 sec)
        wait = max(0.5, min(float(s.get("delay", 1.0)), 60.0))
        time.sleep(wait)
        t = s["type"]
        if t == "click":
            pyautogui.click(s["x"], s["y"])
        elif t == "type_username":
            pyautogui.typewrite(login["user"], interval=0.05)
        elif t == "type_password":
            pyautogui.typewrite(login["password"], interval=0.05)
        elif t in ("type_month", "type_date_from", "type_date_to"):
            # Month wale box me sirf month number likhna hai (jaise 11).
            pyautogui.typewrite(month, interval=0.05)
        elif t == "type_filename":
            # Save As ke naam wale box me aaj ki date wala naam
            pyautogui.typewrite(file_name, interval=0.05)
        elif t == "key" and s.get("key") == "enter":
            pyautogui.press("enter")
        elif t == "key" and s.get("key") == "ctrl+a":
            pyautogui.hotkey("ctrl", "a")
        elif t == "key" and s.get("key") == "ctrl+c":
            pyautogui.hotkey("ctrl", "c")
        elif t == "wait":
            time.sleep(s.get("seconds", 2))
    return True


# ------------------------------------------------------------
#  Sheet paste wala hissa
# ------------------------------------------------------------

def read_clipboard_text():
    """Laptop ke clipboard se text padho. Excel (server par) se
    Ctrl+C kiya hua data Remote Desktop ke clipboard se laptop
    par khud aa jata hai."""
    try:
        import tkinter as tk
        root = tk.Tk()
        root.withdraw()
        try:
            data = root.clipboard_get()
        except Exception:
            data = ""
        root.destroy()
        return data or ""
    except Exception:
        return ""


def parse_rg1_data(text):
    """Clipboard ke text ko rows me todo aur JAANCHO ki ye
    RG1 wala data hi hai (header me 'Product Code' hona chahiye).
    Sahi na ho to None - galat data Sheet me kabhi nahi jayega."""
    if not text or "Product Code" not in text:
        return None
    rows = []
    for row in csv.reader(io.StringIO(text), delimiter="\t"):
        while row and row[-1] == "":
            row.pop()  # aakhri khaali column hatao
        if any(c.strip() for c in row):
            rows.append(row)
    if len(rows) < 10 or rows[0][0].strip() != "Product Code":
        return None
    return rows


def load_paste_config():
    cfg = {}
    if os.path.exists(CONFIG_FILE):
        for line in open(CONFIG_FILE, encoding="utf-8"):
            line = line.strip()
            if "=" in line and not line.startswith("#"):
                k, v = line.split("=", 1)
                cfg[k.strip()] = v.strip()
    return cfg


def paste_into_sheet(rows):
    """Data ko 'auto pasting' Google Sheet me bhejo (purani list
    hatakar nayi list). Raasta: sheet me laga Apps Script (Code.gs)
    jo ek khaas link (web app) se data leta hai. Koi password nahi
    chahiye - link ke saath ek token jata hai jo sirf tumhare
    laptop par hai."""
    cfg = load_paste_config()
    url = cfg.get("WEBAPP_URL", "")
    token = cfg.get("TOKEN", "")
    if not url:
        print("\n!! Sheet paste wala setup abhi baki hai !!")
        print("paste_config.txt me WEBAPP_URL khaali hai.")
        print("README ke 'Apps Script setup' wale steps ek baar kar lo -")
        print("phir roz ka paste khud hoga. Abhi ke liye copy hua data")
        print("rg1_last_data.tsv me save kar diya hai, kuch khoya nahi.")
        return False
    body = json.dumps({"token": token, "values": rows}).encode("utf-8")
    req = urllib.request.Request(url, data=body,
                                 headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            result = json.loads(resp.read().decode("utf-8"))
    except Exception as e:
        print(f"\n!! Sheet tak data nahi pahuncha: {e}")
        print("Data rg1_last_data.tsv me save hai - Muse ko bhej dena, woh paste kar dega.")
        return False
    if result.get("ok"):
        print(f"\n*** GOOGLE SHEET MEIN PASTE HO GAYA: {result.get('rows')} rows ***")
        return True
    print(f"\n!! Sheet ne mana kar diya: {result.get('error')}")
    print("Data rg1_last_data.tsv me save hai - Muse ko dikha dena.")
    return False


def sheet_paste_phase():
    print(f"\nExcel se copy hua data aane ka {WAIT_CLIPBOARD} second wait...")
    time.sleep(WAIT_CLIPBOARD)
    text = read_clipboard_text()
    rows = parse_rg1_data(text)
    if rows is None:
        print("\n!! Clipboard me RG1 wala data nahi mila !!")
        print("Ho sakta hai recording me aakhir wale copy steps (Desktop folder")
        print("se file kholna, Ctrl+A, Ctrl+C) miss ho gaye hon, ya koi step")
        print("atak gaya ho. 'screenshots' folder ki aakhri screenshot Muse ko")
        print("bhej do - woh dekh kar bata dega kahan atka tha.")
        return
    # Backup hamesha rakho - kuch bhi ho, data khoye na
    with open(BACKUP_FILE, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter="\t")
        w.writerows(rows)
    print(f"Data mil gaya: {len(rows)} rows (header samet). Backup: rg1_last_data.tsv")
    paste_into_sheet(rows)


def main():
    month, dfrom, dto = report_month()
    file_name = "RG1_" + dto.strftime("%Y-%m-%d")
    print("=" * 55)
    print("  RG1 Stock Trial - Auto Report (EK BUTTON)")
    print(f"  Month: {month}  (report dates: {dfrom:%d/%m/%Y} se {dto:%d/%m/%Y})")
    print(f"  File: {file_name}.xls")
    print("=" * 55)

    login = load_login()

    open_remote_desktop()
    print(f"{WAIT_AFTER_CONNECT} second ruk raha hoon - RDP aur Remote App panel aane do...")
    time.sleep(WAIT_AFTER_CONNECT)
    save_shot("run_start_panel.png")

    ok = replay_steps(month, login, file_name)
    if ok:
        time.sleep(WAIT_AFTER_STEPS)
        save_shot("run_end.png")
        print("\nERP wala hissa ho gaya - ab Sheet paste wala hissa chal raha hai...")
        sheet_paste_phase()
    print("\nScript khatm. Roz bas RG1_Report_Chalao.bat par double-click karna hai.")


if __name__ == "__main__":
    main()
