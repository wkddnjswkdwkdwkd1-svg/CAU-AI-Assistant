import re
from datetime import datetime
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup


BASE_URL = "https://semikrprogram.com"


def get_semi_programs():
    response = requests.get(
        BASE_URL,
        timeout=10
    )
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")

    programs = []
    cards = soup.select(".list_text_div")

    for card in cards:
        title_tag = card.select_one(".pr_big_title")
        info_tag = card.select_one("strong.date-wrap")
        period_tag = card.select_one(".date .eng-text")

        if title_tag is None:
            continue

        title = title_tag.get_text(" ", strip=True)

        if "반도체공정" not in title:
            continue

        info = ""
        period = ""
        link = ""
        status = "일정 미정"
        sort_date = datetime.min

        if info_tag is not None:
            info = info_tag.get_text(" ", strip=True)

        if period_tag is not None:
            period = period_tag.get_text(" ", strip=True)

        li_tag = card.find_parent("li")

        if li_tag is not None:
            onclick = li_tag.get("onclick", "")

            match = re.search(
                r"location\.href=['\"]([^'\"]+)['\"]",
                onclick
            )

            if match is not None:
                relative_link = match.group(1)
                link = urljoin(BASE_URL, relative_link)

        if period:
            numbers = re.findall(r"\d+", period)

            if len(numbers) >= 3:
                year = int(numbers[0])
                start_month = int(numbers[1])
                start_day = int(numbers[2])
                end_month = int(numbers[-2])
                end_day = int(numbers[-1])

                sort_date = datetime(
                    year,
                    start_month,
                    start_day
                )

                end_date = datetime(
                    year,
                    end_month,
                    end_day
                )

                if end_date.date() < datetime.today().date():
                    status = "마감"
                else:
                    status = "모집 중"

        programs.append({
            "title": title,
            "info": info,
            "period": period,
            "link": link,
            "source": "SEMI Korea",
            "category": "교육·실습",
            "status": status,
            "sort_date": sort_date
        })

    return programs


if __name__ == "__main__":
    programs = get_semi_programs()

    for program in programs:
        print("=" * 60)
        print("제목:", program["title"])
        print("안내:", program["info"])
        print("사전등록기간:", program["period"])
        print("상태:", program["status"])
        print("정렬 날짜:", program["sort_date"])
        print("링크:", program["link"])