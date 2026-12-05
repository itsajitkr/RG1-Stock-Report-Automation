# ============================================================
#  RG1 Stock Trial - Steps Recorder
#  Ek baar ye chalao, phir ERP mein normal jaise report nikalo.
#  Script tumhare CLICKS aur unke beech ka TIME yaad kar legi
#  (steps.json mein) - taaki roz wali script bilkul waisi hi
#  jagah aur waisi hi speed se chale.
#
#  Is recorder mein koi F1-F12 wali key NAHI hai (laptops par
#  woh dikkat karti hai). Marker ke liye Ctrl+Shift ke saath
#  akshar wali keys hain - Ctrl aur Shift dabaye rakh kar:
#       U = User Name yahan type hoga
#       P = Password yahan type hoga
#       M = Month yahan type hoga
#       N = File ka Naam yahan type hoga (Save As wale box me)
#       Q = Recording BAND (steps save ho jayenge)
#
#  SURAKSHA: Tumhara koi password ya type ki hui cheez record
#  NAHI hoti. Sirf mouse clicks, Enter, Ctrl+A / Ctrl+C aur
#  upar wale marker note hote hain. Password type karna
#  bilkul safe hai.
#
#  Kaise use karein:
#   1. Remote Desktop CONNECT karo aur Remote App wala panel
#      aane do (jahan SofgenERP dikhta hai) - ERP abhi mat kholo
#   2. VS Code ke terminal mein:  python record_steps.py
#   3. Ab pehla click SofgenERP par karo, phir jaise roz karte ho
#   4. ERP LOGIN screen par:
#        User Name box mein CLICK karo, phir Ctrl+Shift+U dabao
#        Password box mein CLICK karo, phir Ctrl+Shift+P dabao
#        (kuch type mat karo - script roz khud login bharegi)
#        Phir apna login HAATH SE karke aage badho
#   5. RG1 Stock Trial tak jao, jaise roz karte ho
#   6. Month wale box mein CLICK karo (jahan tum sirf month
#      likhte ho, jaise 11), phir Ctrl+Shift+M dabao - month
#      haath se MAT likho, script roz khud current month
#      bharega. ERP month se dates khud select kar leta hai.
#   7. Value Option = WithOut Value karo, Print/View = File
#      karo - Save As wali window khulegi. Naam wale box mein
#      naam pehle se select hoga - wahan Ctrl+Shift+N dabao,
#      naam haath se MAT likho (script roz RG1_<date> naam
#      khud likhegi), phir Enter dabao (Save ho jayega).
#   8. Wapas RG1 wali window mein OK dabao, aur "Export To
#      Excel Successful" wale popup par bhi OK dabao.
#   9. Phir jaise roz karte ho: RG1 wali window band karo, ERP
#      band karo, Remote App panel se Desktop folder kholo.
#      Agar sabse nayi RG1 file sabse UPAR nahi hai to
#      "Date modified" wale header par click karke use sabse
#      upar le aao (ye setting server yaad rakh lega), phir
#      aaj wali RG1_<date> file ko double-click karke Excel
#      mein kholo, format wali warning par Yes dabao, aur
#      Ctrl+A (sab select) phir Ctrl+C (copy) dabao.
#  10. Kaam khatm ho to Ctrl+Shift+Q dabao (ya VS Code ke
#      terminal par click karke Ctrl+C) - steps.json banegi
#  11. steps.json file Muse ko chat mein bhej do
# ============================================================
import json
import os
import time
from pynput import mouse, keyboard

BASE = os.path.dirname(os.path.abspath(__file__))
steps = []
recording = [True]
last_time = [time.time()]
pressed = set()

MAX_DELAY = 60  # kisi step se pehle ka wait isse zyada note nahi hoga

# Ctrl+Shift ke saath dabne wale akshar (virtual-key code se bhi pehchan)
VK_LETTERS = {85: "u", 80: "p", 77: "m", 78: "n", 81: "q"}


def note(step):
    now = time.time()
    step["delay"] = round(min(now - last_time[0], MAX_DELAY), 1)
    last_time[0] = now
    steps.append(step)


def on_click(x, y, button, pressed_btn):
    if pressed_btn and str(button) == "Button.left":
        note({"type": "click", "x": int(x), "y": int(y)})
        print(f"Click note hua: ({int(x)}, {int(y)})  -  total steps: {len(steps)}")


def _letter_of(key):
    ch = getattr(key, "char", None)
    if ch:
        return ch.lower()
    vk = getattr(key, "vk", None)
    return VK_LETTERS.get(vk)


def on_press(key):
    pressed.add(key)
    ctrl = any(k in pressed for k in (keyboard.Key.ctrl_l, keyboard.Key.ctrl_r))
    shift = any(k in pressed for k in (keyboard.Key.shift, keyboard.Key.shift_l, keyboard.Key.shift_r))
    if ctrl and shift:
        ch = _letter_of(key)
        if ch == "u":
            note({"type": "type_username"})
            print(">>> User Name marker laga (script roz khud user name bharega)")
        elif ch == "p":
            note({"type": "type_password"})
            print(">>> Password marker laga (script roz khud password bharega)")
        elif ch == "m":
            note({"type": "type_month"})
            print(">>> Month marker laga (script roz current month bharega, jaise 11)")
        elif ch == "n":
            note({"type": "type_filename"})
            print(">>> File Naam marker laga (script roz RG1_<date> naam bharega)")
        elif ch == "q":
            print(">>> Recording band kar raha hoon...")
            recording[0] = False
            return False  # keyboard listener band
        return
    if ctrl and not shift:
        ch = _letter_of(key)
        if ch == "a":
            note({"type": "key", "key": "ctrl+a"})
            print("Ctrl+A note hua (Excel mein sab select)")
        elif ch == "c":
            note({"type": "key", "key": "ctrl+c"})
            print("Ctrl+C note hua (Excel se copy - data laptop par aa jayega)")
        return
    if key == keyboard.Key.enter:
        note({"type": "key", "key": "enter"})
        print("Enter note hua")


def on_release(key):
    pressed.discard(key)


print(__doc__)
print("Recording CHALU hai... ERP mein apna normal kaam karo.")
print("Band karne ke liye: Ctrl+Shift+Q, ya is terminal par click karke Ctrl+C.\n")

try:
    with mouse.Listener(on_click=on_click) as ml, \
         keyboard.Listener(on_press=on_press, on_release=on_release) as kl:
        while recording[0]:
            time.sleep(0.2)
        ml.stop()
except KeyboardInterrupt:
    print("\nCtrl+C mila - recording band kar raha hoon, steps save ho rahe hain...")

out = os.path.join(BASE, "steps.json")
with open(out, "w", encoding="utf-8") as f:
    json.dump(steps, f, indent=2)

print(f"\nHo gaya! {len(steps)} steps save hue steps.json mein.")
print("Ab steps.json file Muse ko chat mein bhej do - main use check karke bata dunga.")
