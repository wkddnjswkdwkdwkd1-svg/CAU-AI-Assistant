from datetime import datetime

import requests


URL = "https://isrc.snu.ac.kr/edu/school/info/week/origin/json"

REFERER_URL = (
    "https://isrc.snu.ac.kr/"
    "edu/school/info/event/schedule"
)


def get_isrc_programs():
    response = requests.post(
        URL,
        timeout=10,
        headers={
            "User-Agent": (
                "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                "AppleWebKit/537.36"
            ),
            "Referer": REFERER_URL
        }
    )

    response.raise_for_status()

    result = response.json()

    if result.get("success") is not True:
        return []

    programs = []

    for item in result.get("data", []):
        title = item.get("NAME", "").strip()
        receive_period = item.get("RECEIVE_DT_STR", "").strip()
        start_text = item.get("START_DT_STR", "").strip()
        end_text = item.get("END_DT_STR", "").strip()
        raw_status = item.get("STATUS", "").strip()
        event_type = item.get("EVENT_TYPE", "").strip()

        if not title:
            continue

        sort_date = datetime.min

        if start_text:
            try:
                sort_date = datetime.strptime(
                    start_text,
                    "%Y-%m-%d"
                )
            except ValueError:
                pass

        status = convert_status(
            raw_status,
            end_text
        )

        period = ""

        if start_text and end_text:
            period = (
                f"{start_text} ~ {end_text}"
            )
        elif start_text:
            period = start_text

        programs.append({
            "title": title,
            "info": event_type,
            "period": period,
            "receive_period": receive_period,
            "link": REFERER_URL,
            "source": "서울대학교 ISRC",
            "category": "교육·실습",
            "status": status,
            "sort_date": sort_date
        })

    return programs


def convert_status(raw_status, end_text):
    if end_text:
        try:
            end_date = datetime.strptime(
                end_text,
                "%Y-%m-%d"
            )

            if end_date.date() < datetime.today().date():
                return "마감"

        except ValueError:
            pass

    if raw_status == "예약":
        return "모집 중"

    return raw_status or "일정 미정"


if __name__ == "__main__":
    programs = get_isrc_programs()

    for program in programs:
        print("=" * 70)
        print("제목:", program["title"])
        print("교육종류:", program["info"])
        print("접수기간:", program["receive_period"])
        print("교육기간:", program["period"])
        print("상태:", program["status"])
        print("정렬날짜:", program["sort_date"])
        print("링크:", program["link"])