# Fills YOUR OWN Google Form with 30 TEST entries (marked "TEST-") to check
# the Sheet / charts. Delete them afterwards: Responses tab > ⋮ > Delete all responses.
#
# Setup:
#   1. Form editor > ⋮ > Get pre-filled link > fill every question > Get link > Copy.
#   2. Replace the entry.XXXX numbers below with the ones from that link.
#   3. Make every choice text match the form's options EXACTLY.
#   4. pip install requests   then   python fill_form.py

import random
import time

import requests

FORM_ID = "1FAIpQLSdmSzKDVt0QZKVkajGm5_zA1SWNNdoH_o3225ukO6N-SlVNIQ"
URL = f"https://docs.google.com/forms/d/e/{FORM_ID}/formResponse"
COUNT = 30

names = ["أحمد", "منة", "يوسف", "نور", "كريم", "سلمى", "عمر", "فرح", "مصطفى", "هنا"]
cities = ["القاهرة", "الجيزة", "إسكندرية", "المنصورة", "طنطا", "أسيوط", "الزقازيق"]
ages = ["18-24", "25-34", "35-44"]  # must match the form's choices exactly
comments = [
    "الفكرة حلوة جدًا بس محتاجة شوية تنظيم",
    "بصراحة عجبتني، ياريت يبقى فيه أكتر من كده",
    "كويسة بس الأسعار عالية شوية",
    "تحفة والله، ربنا يوفقكم",
    "مش بطالة، بس محتاجة دعاية أكتر",
    "أنا شايف إنها مفيدة جدًا للشباب",
    "محتاجين تهتموا بالتفاصيل أكتر شوية",
]


def build_entry(i):
    return {
        "entry.123456789": f"TEST-{i} {random.choice(names)}",  # name question
        "entry.987654321": random.choice(cities),               # city question
        "entry.111111111": random.choice(ages),                 # age question
        "entry.222222222": random.choice(comments),             # comment question
        # Checkbox question: give a list, one item per ticked option
        # "entry.333333333": ["Option A", "Option C"],
        # Multi-page form: uncomment and list every page index
        # "pageHistory": "0,1",
    }


def main():
    ok = 0
    for i in range(1, COUNT + 1):
        r = requests.post(URL, data=build_entry(i), timeout=20)
        status = "OK" if r.status_code == 200 else f"FAILED ({r.status_code})"
        ok += r.status_code == 200
        print(f"{i:>2}/{COUNT} {status}")
        time.sleep(random.uniform(1, 3))
    print(f"\nDone: {ok}/{COUNT} accepted.")
    if ok < COUNT:
        print("Failures usually mean a wrong entry ID or a choice text that "
              "doesn't match the form exactly.")


if __name__ == "__main__":
    main()
