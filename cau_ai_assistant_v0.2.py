import requests
from bs4 import BeautifulSoup

url = "https://e3home.cau.ac.kr/em/em_1.php"

response = requests.get(url)

soup = BeautifulSoup(response.text, "html.parser")

rows = soup.select("tr.even, tr.odd")
notices = []
for row in rows:
    title = row.find("a").text.strip()
    date = row.find(class_="td_datetime").text.strip() #공백 줄바꿈 탭을 제거해줌
    notice = {
        "title" : title,
        "date" : date
    }
    notices.append(notice)

import json

print(json. dumps(notices, indent=4, ensure_ascii=False))