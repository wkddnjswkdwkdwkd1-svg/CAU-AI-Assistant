import json
import re
from datetime import datetime, timezone

import requests


URL = "https://www.sptakorea.com/spta-book"


def get_spta_programs():
    response = requests.get(
        URL,
        timeout=15,
        headers={
            "User-Agent": (
                "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                "AppleWebKit/537.36"
            )
        }
    )
    response.raise_for_status()

    html = response.text
    programs = []

    # Wix HTML 안에 포함된 각 COURSE 데이터 추출
    pattern = re.compile(
        r'(\{"id":"[^"]+".*?"type":"COURSE".*?'
        r'"displayOnlyNoBookFlow":true\})',
        re.DOTALL
    )

    course_matches = pattern.findall(html)

    print("찾은 교육 개수:", len(course_matches))

    for course_text in course_matches:
        try:
            course = json.loads(course_text)
        except json.JSONDecodeError:
            continue

        title = course.get("name", "").strip()

        if not title:
            continue

        description = course.get("description", "").strip()

        payment = course.get("payment", {})
        custom_payment = payment.get("custom", {})
        price = custom_payment.get("description", "").strip()

        schedule = course.get("schedule", {})
        start_text = schedule.get("firstSessionStart", "")
        end_text = schedule.get("lastSessionEnd", "")

        start_date = parse_wix_date(start_text)
        end_date = parse_wix_date(end_text)

        period = format_period(start_date, end_date)

        urls = course.get("urls", {})
        service_page = urls.get("servicePage", {})
        link = service_page.get("url", "")

        locations = course.get("locations", [])
        location = ""

        if locations:
            calculated_address = locations[0].get(
                "calculatedAddress",
                {}
            )

            address = calculated_address.get(
                "formattedAddress",
                ""
            )

            room = calculated_address.get("hint", "").strip()

            location = address

            if room:
                location = f"{address} {room}"

        status = get_status(end_date)


        if start_date is not None:
            sort_date = start_date.replace(tzinfo=None)
        else:
            sort_date = datetime.min    


        programs.append({
            "title": title,
            "info": location,
            "price": price,
            "description": description,
            "period": period,
            "link": link,
            "source": "SPTA",
            "category": "교육·실습",
            "status": status,
            "sort_date": sort_date
        })

    return programs


def parse_wix_date(date_text):
    if not date_text:
        return None

    try:
        return datetime.fromisoformat(
            date_text.replace("Z", "+00:00")
        )
    except ValueError:
        return None


def format_period(start_date, end_date):
    if start_date is None or end_date is None:
        return ""

    return (
        f"{start_date.year}년 "
        f"{start_date.month}월 {start_date.day}일"
        f" ~ "
        f"{end_date.month}월 {end_date.day}일"
    )


def get_status(end_date):
    if end_date is None:
        return "일정 미정"

    today = datetime.now(timezone.utc).date()

    if end_date.date() < today:
        return "마감"

    return "모집 중"


if __name__ == "__main__":
    programs = get_spta_programs()

    for program in programs:
        print("=" * 70)
        print("제목:", program["title"])
        print("교육시간:", program["description"])
        print("교육비:", program["price"])
        print("장소:", program["info"])
        print("교육기간:", program["period"])
        print("상태:", program["status"])
        print("링크:", program["link"])

