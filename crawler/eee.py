import re

import requests
from bs4 import BeautifulSoup
from datetime import datetime
from urllib.parse import urljoin


URL = "https://e3home.cau.ac.kr/em/em_1.php"


def get_notices():
    response = requests.get(URL)

    soup = BeautifulSoup(response.text, "html.parser")

    rows = soup.select("tr.even, tr.odd")
    notices = []

    for row in rows:
        title_tag = row.select_one(".bo_tit a")
        date_tag = row.select_one(".td_datetime")

        if title_tag is None or date_tag is None:
            continue


        href = title_tag.get("href", "")
        match = re.search(r"\d+", href)

        if match is None:
            continue

        notice_id = match.group()
        sort_date = datetime.strptime(
            date_tag.text.strip(),
            "%Y.%m.%d"
        )
        notices.append({
            "id": notice_id,
            "title": title_tag.text.strip(),
            "date": date_tag.text.strip(),
            "sort_date": sort_date,
            "category": "학과 공지",
            "source": "중앙대학교 전자전기공학부"
        })

    return notices

def get_notice_detail(notice_id):
    data = {
        "idx": "",
        "p_idx": notice_id,
        "s_kind": "",
        "s_scroll": "",
        "s_key": "",
        "p_page": "1",
        "code": "b_1",
        "p_listtype": "",
        "p_mode": "view",
        "mode": "",
        "p_pgfile": "/em/em_1.php"
    }
    
    session = requests.Session()

    session.get(URL)
    response = session.post(URL, data=data)

    soup = BeautifulSoup(response.text, "html.parser")

    title_tag = soup.select_one(".em_a_wrap_tit")
    content_tag = soup.select_one("#em_w_con1")

    if title_tag is None or content_tag is None:
        return None

    base_url = "https://e3home.cau.ac.kr"

    for img in content_tag.select("img"):
        src = img.get("src")

        if src:
            img["src"] = urljoin(base_url, src)

    return {
        "title": title_tag.get_text(" ", strip=True),
        "content": str(content_tag)
    }
    
if __name__ == "__main__":
    notices = get_notices()

    print(notices)