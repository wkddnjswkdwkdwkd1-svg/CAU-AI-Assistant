from flask import Flask, render_template, request

from crawler.eee import get_notice_detail, get_notices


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

    if selected_category == "전체":
        items = notices
    else:
        items = [
            notice
            for notice in notices
            if notice["category"] == selected_category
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