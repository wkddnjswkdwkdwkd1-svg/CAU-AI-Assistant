from datetime import datetime

from flask import Flask, render_template, request

from crawler.eee import get_notice_detail, get_notices
from crawler.semi import get_semi_programs
from crawler.spta import get_spta_programs
from crawler.isrc import get_isrc_programs


app = Flask(__name__)


CATEGORIES = [
    "전체",
    "학과 공지",
    "채용·인턴",
    "공모전·대외활동",
    "교육·실습"
]


@app.route("/")
def home():
    selected_category = request.args.get("category", "전체")

    notices = get_notices()

    try:
        isrc_programs = get_isrc_programs()
    except Exception as error:
        print("ISRC 크롤링 오류:", error)
        isrc_programs = []

    try:
        semi_programs = get_semi_programs()
    except Exception as error:
        print("SEMI 크롤링 오류:", error)
        semi_programs = []

    try:
        spta_programs = get_spta_programs()
    except Exception as error:
        print("SPTA 크롤링 오류:", error)
        spta_programs = []

    all_items = notices + semi_programs + spta_programs + isrc_programs

    all_items.sort(
        key=lambda item: item.get("sort_date", datetime.min),
        reverse=True
    )

    if selected_category == "전체":
        items = all_items
    else:
        items = [
            item
            for item in all_items
            if item["category"] == selected_category
        ]

    return render_template(
        "index.html",
        items=items,
        categories=CATEGORIES,
        selected_category=selected_category
    )


@app.route("/notice/<notice_id>")
def notice_detail(notice_id):
    notice = get_notice_detail(notice_id)

    if notice is None:
        return "공지사항을 찾을 수 없습니다.", 404

    return render_template(
        "notice_detail.html",
        notice=notice
    )


if __name__ == "__main__":
    app.run(debug=True)