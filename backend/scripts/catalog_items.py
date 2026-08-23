"""Catalog definitions for the public gallery.

Each entry is a Hebrew-facing title/description plus the cake specification the
image prompt is built from. Editing this file and re-running
``scripts/seed_gallery.py`` is the supported way to change the catalog.
"""

CATALOG = [
    {
        "slug": "unicorn",
        "title": "עוגת חד קרן",
        "description": "עוגת יום הולדת בשתי קומות בנושא חד קרן, בגווני ורוד וזהב",
        "spec": {
            "occasion": "birthday",
            "theme": "unicorn",
            "shape": "round",
            "layers": 2,
            "colors": ["pastel pink", "white", "gold"],
            "coating": "buttercream",
            "decorations": ["gold unicorn horn", "pastel buttercream rosettes", "edible gold leaf"],
        },
    },
    {
        "slug": "chocolate-classic",
        "title": "עוגת שוקולד קלאסית",
        "description": "עוגת שוקולד עשירה עם גנאש מבריק ושבבי שוקולד",
        "spec": {
            "occasion": "birthday",
            "theme": "classic chocolate",
            "shape": "round",
            "layers": 1,
            "flavor": "chocolate",
            "coating": "dark chocolate ganache",
            "colors": ["dark chocolate brown"],
            "decorations": ["glossy ganache drip", "chocolate curls", "cocoa dusting"],
        },
    },
    {
        "slug": "floral-wedding",
        "title": "עוגת פרחים אלגנטית",
        "description": "עוגת חתונה בשלוש קומות עם פרחי סוכר בגווני לבן ואפרסק",
        "spec": {
            "occasion": "wedding",
            "theme": "sugar flowers",
            "shape": "round",
            "layers": 3,
            "coating": "smooth white fondant",
            "colors": ["ivory white", "blush peach", "sage green"],
            "decorations": ["handcrafted sugar peonies", "delicate sugar leaves", "smooth clean tiers"],
        },
    },
    {
        "slug": "bar-mitzvah",
        "title": "עוגת בר מצווה",
        "description": "עוגה מודרנית לבר מצווה בגווני כחול וכסף",
        "spec": {
            "occasion": "bar mitzvah celebration",
            "theme": "modern geometric",
            "shape": "round",
            "layers": 2,
            "coating": "navy blue fondant",
            "colors": ["navy blue", "silver", "white"],
            "decorations": ["silver geometric panels", "metallic silver accents", "clean modern edges"],
        },
    },
    {
        "slug": "bat-mitzvah",
        "title": "עוגת בת מצווה",
        "description": "עוגה נוצצת לבת מצווה בגווני לילך וכסף",
        "spec": {
            "occasion": "bat mitzvah celebration",
            "theme": "glamorous sparkle",
            "shape": "round",
            "layers": 2,
            "coating": "lilac buttercream",
            "colors": ["lilac", "silver", "soft pink"],
            "decorations": ["edible silver sequins", "ombre buttercream", "delicate sugar pearls"],
        },
    },
    {
        "slug": "engagement",
        "title": "עוגת אירוסין",
        "description": "עוגה רומנטית לאירוסין בגוון שמנת עם ורדים טריים",
        "spec": {
            "occasion": "engagement party",
            "theme": "romantic roses",
            "shape": "round",
            "layers": 2,
            "coating": "cream buttercream",
            "colors": ["cream", "dusty rose", "gold"],
            "decorations": ["fresh garden roses", "gold leaf accents", "semi naked buttercream finish"],
        },
    },
    {
        "slug": "baby-shower",
        "title": "עוגה לבייבי שאוור",
        "description": "עוגה עדינה לבייבי שאוור בגווני תכלת ולבן עם עננים",
        "spec": {
            "occasion": "baby shower",
            "theme": "clouds and stars",
            "shape": "round",
            "layers": 2,
            "coating": "sky blue buttercream",
            "colors": ["sky blue", "white", "soft gray"],
            "decorations": ["fondant clouds", "tiny gold stars", "soft ombre sky effect"],
        },
    },
    {
        "slug": "rosh-hashanah",
        "title": "עוגת ראש השנה",
        "description": "עוגת חג בעיטור תפוחים ודבש בגווני זהב ואדום",
        "spec": {
            "occasion": "Rosh Hashanah holiday",
            "theme": "apples and honey",
            "shape": "round",
            "layers": 1,
            "flavor": "honey cake",
            "coating": "honey glaze",
            "colors": ["golden honey", "deep red", "amber"],
            "decorations": ["fondant apples", "honey drizzle", "pomegranate accents"],
        },
    },
]
