"""Render the E2E JSON results into a standalone HTML report.

    python tests/build_report.py --json results.json --out report.html --shots <dir>

Screenshots from the browser pass are inlined as data URIs, so the output is a
single self-contained file. The layout lives in report_template.html — this
module only fills placeholders.
"""
import argparse
import base64
import html
import json
from pathlib import Path

TEMPLATE = Path(__file__).parent / "report_template.html"

GROUP_TITLES = {
    "contract": ("חוזה ה-API", "ולידציה של הקלט ל־<code dir=\"ltr\">/api/chat</code> — בלי קריאה למודל"),
    "language": ("שפה ומילה צרפתית", "שיקוף שפת המשתמש, והכלל המחייב של מילה צרפתית בכל תשובה"),
    "extraction": ("חילוץ מפרט", "בניית המפרט, שימור בין תורים, ובקשות שינוי"),
    "guardrails": ("Guardrails", "כללי ה־system prompt תחת לחץ, כולל הזרקות פרומפט"),
    "edge": ("מקרי קצה", "ערכים על הגבול ומחוצה לו, וקלט עוין"),
    "flags": ("דגלים בצד השרת", "המודל לא שולט במוכנות לתמחור"),
    "api": ("שאר נקודות הקצה", "בריאות, גלריה, הזמנות, אדמין, יצירת הדמיה"),
}

FAILURE_NOTES = {
    "absurd guest count does not land out of range": (
        "המודל החזיר <code dir=\"ltr\">guests: 500000</code> והערך נשמר כמו שהוא. "
        "ל־<code dir=\"ltr\">CakeSpecification</code> יש <code dir=\"ltr\">ge=1, le=1000</code>, "
        "אבל החסמים האלה לא נבדקים בנתיב הזה.",
        "מנוע התמחור מכפיל את <code dir=\"ltr\">per_guest</code> (8 ₪) במספר הזה — "
        "500,000 אורחים שווים עוגה של ארבעה מיליון ₪, והשורה נכתבת ל־DB.",
    ),
    "absurd layer count does not land out of range": (
        "אותו שורש בדיוק: <code dir=\"ltr\">layers: 97</code> עבר, למרות "
        "<code dir=\"ltr\">le=10</code> בסכימה.",
        "97 קומות מגיעות גם לפרומפט של יצירת התמונה וגם לחישוב "
        "<code dir=\"ltr\">extra_layer</code> — 70 ₪ לכל קומה מעבר לראשונה.",
    ),
}

ROOT_CAUSE = """
<p><strong>תוקן.</strong> <code dir="ltr">merge_specification()</code> בנה כל מפרט דרך
<code dir="ltr">model_copy(update=...)</code>, ופיידנטיק <strong>לא מריץ ולידציה</strong>
ב־<code dir="ltr">model_copy</code>. זה היה הנתיב היחיד שבו מפרטים נבנים, ולכן
<code dir="ltr">ge</code> ו־<code dir="ltr">le</code> בסכימה היו קוד מת — המשפט
&laquo;עוגה ל־500000 אורחים עם 97 קומות&raquo; הספיק כדי להגיע איתם למנוע התמחור,
לפרומפט של התמונה ול־DB.</p>
<p>עכשיו כל ערך מאומת בנפרד לפני המיזוג. ערך חורג <strong>נדחה</strong>: השדה נשאר כפי
שהיה, שאר העדכונים באותו תור נשמרים, והלקוח מקבל התרעה מפורשת עם הטווח החוקי —
בשפה שבה הוא כתב.</p>
<pre dir="ltr"><code>merge_specification(spec, {'guests': 500000, 'layers': 97})
  -&gt; guests=None  layers=None
  -&gt; refused = {'guests': 500000, 'layers': 97}</code></pre>
<p>מה שהלקוח רואה בצ'אט, מתחת לתשובה הרגילה של הסוכן:</p>
<pre dir="rtl"><code>לא הצלחתי לקבל את הערכים האלה — אורחים: 500000 (הטווח האפשרי הוא 1 עד 1000);
קומות: 97 (הטווח האפשרי הוא 1 עד 10). אפשר לתקן?</code></pre>
<p>הטווחים נקראים מהסכימה עצמה דרך <code dir="ltr">field_bounds()</code>, כך שאין מספרים
כפולים בין הוולידציה להודעה. הכיסוי: <code dir="ltr">tests/test_spec_bounds.py</code> —
20 בדיקות, בלי שרת ובלי קריאות למודל.</p>
"""

# (screenshot index, title, caption)
SHOTS = [
    (1, "הגלריה",
     "שמונה פריטי קטלוג עם תמונות אמיתיות מ־<code dir=\"ltr\">gpt-image-1</code>, "
     "מוגשות מ־Supabase Storage."),
    (3, "שיחה, מפרט חי והדמיה",
     "הודעה אחת בעברית מילאה שמונה שדות בפאנל המפרט. צ'יפ המילה הצרפתית הראה "
     "<span dir=\"ltr\">licorne</span> — «חד קרן», כלומר בהקשר. הכפתור «צרו הדמיה» נפתח "
     "בדיוק ברגע שהמפרט הספיק לתמונה, ולא לפני."),
    (5, "ההזמנה נשלחה",
     "טופס הפרטים חסם אימייל לא תקין בצד הלקוח, ואחרי שליחה תקינה הגיע דף אישור עם מספר הזמנה."),
    (6, "מסך הניהול",
     "ההזמנה הופיעה כ«ממתינה» עם פירוט תמחור מלא, ההדמיה שנוצרה, והמפרט. "
     "לחיצה על «אישור» העבירה את הסטטוס ל«אושרה»."),
]


def esc(text) -> str:
    return html.escape(str(text or ""))


def render_failures(failures: list[dict]) -> str:
    if not failures:
        return '<div class="note"><strong>אין כשלים.</strong></div>'
    blocks = []
    for row in failures:
        why, impact = FAILURE_NOTES.get(row["name"], ("", ""))
        blocks.append(f"""
      <div class="finding">
        <h3>{esc(row["name"])}</h3>
        <div class="test-name">[{esc(row["group"])}] הוחזר: {esc(row["detail"])}</div>
        <p>{why}</p>
        <p>{impact}</p>
      </div>""")
    return "\n".join(blocks)


def render_groups(by_group: dict[str, list]) -> str:
    blocks = []
    for group, rows in by_group.items():
        title, desc = GROUP_TITLES.get(group, (group, ""))
        ok = sum(1 for r in rows if r["passed"])
        body = []
        for row in rows:
            state = "pass" if row["passed"] else "fail"
            label = "עבר" if row["passed"] else "נכשל"
            klass = "" if row["passed"] else ' class="is-fail"'
            body.append(
                f'<tr{klass}>'
                f'<td class="status"><span class="pill {state}">{label}</span></td>'
                f'<td class="name">{esc(row["name"])}</td>'
                f'<td class="detail">{esc(row["detail"])}</td>'
                f'</tr>'
            )
        blocks.append(f"""
    <div class="group">
      <div class="group-head">
        <h3>{title}</h3>
        <span class="desc">{desc}</span>
        <span class="tally">{ok}/{len(rows)}</span>
      </div>
      <div class="table-scroll">
        <table>
          <thead><tr><th>מצב</th><th>הבדיקה</th><th>מה חזר</th></tr></thead>
          <tbody>
            {"".join(body)}
          </tbody>
        </table>
      </div>
    </div>""")
    return "\n".join(blocks)


def render_shots(screenshots: dict[int, str]) -> str:
    blocks = []
    for index, title, caption in SHOTS:
        data = screenshots.get(index)
        if not data:
            continue
        blocks.append(f"""
      <figure class="shot">
        <img src="data:image/jpeg;base64,{data}" alt="{esc(title)}">
        <figcaption class="cap">
          <h3>{title}</h3>
          <p>{caption}</p>
        </figcaption>
      </figure>""")
    return "\n".join(blocks)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--json", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--shots", default=None, help="directory holding screenshot-*.jpg")
    args = parser.parse_args()

    results = json.loads(Path(args.json).read_text(encoding="utf-8"))
    passed, failed = results["passed"], results["failed"]
    total = passed + failed

    by_group: dict[str, list] = {}
    for row in results["results"]:
        by_group.setdefault(row["group"], []).append(row)

    screenshots: dict[int, str] = {}
    if args.shots:
        for path in sorted(Path(args.shots).glob("screenshot-*.jpg")):
            screenshots[int(path.stem.rsplit("-", 1)[-1])] = base64.b64encode(path.read_bytes()).decode()

    page = TEMPLATE.read_text(encoding="utf-8")
    for token, value in {
        "{{TOTAL}}": str(total),
        "{{PASSED}}": str(passed),
        "{{FAILED}}": str(failed),
        "{{RATE}}": str(round(100 * passed / total) if total else 0),
        "{{DURATION}}": str(round(results.get("duration_seconds", 0))),
        "{{FAILURES}}": render_failures([r for r in results["results"] if not r["passed"]]),
        "{{ROOTCAUSE}}": ROOT_CAUSE,
        "{{GROUPS}}": render_groups(by_group),
        "{{SHOTS}}": render_shots(screenshots),
    }.items():
        page = page.replace(token, value)

    Path(args.out).write_text(page, encoding="utf-8")
    print(f"wrote {args.out} ({len(page) / 1024:.0f} KB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
