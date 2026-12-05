# ============================================================
#  ERP Login Setup - sirf EK BAAR chalana hai
#
#  Tumhara ERP User Name aur Password tumhare laptop par hi
#  Windows ki suraksha se band hokar save hoga (login.dat).
#  Password Muse ko KABHI nahi jata - chat mein mat bhejna,
#  yahan apne laptop par hi type karna hai.
#
#  Password type karte time screen par kuch dikhai nahi dega -
#  ye normal hai, ghabrana mat. Bas type karke Enter dabao.
#
#  Chalane ke liye (VS Code terminal mein):
#       python setup_login.py
# ============================================================
import base64
import getpass
import json
import os

from dpapi import protect

BASE = os.path.dirname(os.path.abspath(__file__))

print("ERP ka User Name likho:")
user = input("> ").strip()
pw = getpass.getpass("ERP ka Password likho (dikhai nahi dega, normal hai): ")

data = json.dumps({"user": user, "password": pw}).encode("utf-8")
enc = base64.b64encode(protect(data)).decode("ascii")

with open(os.path.join(BASE, "login.dat"), "w", encoding="ascii") as f:
    f.write(enc)

print("\nHo gaya! Login save ho gaya (login.dat file mein, band karke).")
print("Ab roz wali script (rg1_auto.py) ERP login khud bhar degi.")
print("Jab password badle, to ye setup dobara chala lena.")
