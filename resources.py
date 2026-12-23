"""Curated learning resources. Goal: ONE clear 'best pick' per topic plus an ordered learning path per subject.
Direct links below were verified; YouTube picks open results scoped to a top creator for that subject.
To pin an exact video, add it to PINNED_VIDEOS as {(subject_key, topic_lower): url}."""
import urllib.parse as up

q = up.quote_plus
YT = lambda s: f"https://www.youtube.com/results?search_query={q(s)}"
SITE = lambda site, s: f"https://www.google.com/search?q={q('site:' + site + ' ' + s)}"
NPTEL = "https://nptel.ac.in/courses/"

KEYS = (("database", "dbms"), ("dbms", "dbms"), ("operating", "os"), ("network", "cn"), ("algorithm", "daa"),
        ("data structure", "ds"), ("machine learning", "ml"), ("python", "py"))
# (primary creator, alternate creator)
CREATORS = {"dbms": ("Gate Smashers", "Neso Academy"), "os": ("Gate Smashers", "Neso Academy"),
            "cn": ("Neso Academy", "Gate Smashers"), "daa": ("Abdul Bari", "Jenny's Lectures"),
            "ds": ("Jenny's Lectures", "Abdul Bari"), "ml": ("StatQuest with Josh Starmer", "freeCodeCamp.org"),
            "py": ("freeCodeCamp.org", "Corey Schafer")}
PINNED_VIDEOS = {}
TOPIC_NOTES = {("dbms", "normalization"): ("DataCamp: Normalization with SQL examples", "https://www.datacamp.com/tutorial/normalization-in-dbms")}

PATHS = {
 "dbms": [
  ("Start here: NPTEL DBMS, IIT Kharagpur (8 weeks, free)", NPTEL + "106105175", "course", "8 wks"),
  ("Alternative: NPTEL Intro to Database Systems, IIT Madras", NPTEL + "106106095", "course", "12 wks"),
  ("Hands-on SQL: freeCodeCamp SQL & Databases full course", "https://www.freecodecamp.org/news/sql-and-databases-full-course/", "course", "4 hrs"),
  ("Quick notes: TutorialsPoint DBMS tutorial", "https://tutorialspoint.com/dbms/index.htm", "notes", "self-paced"),
  ("Go deeper: freeCodeCamp database internals course", "https://www.freecodecamp.org/news/learn-databases-in-depth/", "course", "4 hrs")],
 "os": [
  ("Start here: NPTEL Intro to Operating Systems, IIT Madras", NPTEL + "106106144", "course", "8 wks"),
  ("Alternative: NPTEL Operating System, IIT Delhi", NPTEL + "106102132", "course", "12 wks"),
  ("Fundamentals: NPTEL OS Fundamentals, IIT Kharagpur", NPTEL + "106105214", "course", "12 wks"),
  ("Notes and practice: GeeksforGeeks Operating Systems", SITE("geeksforgeeks.org", "operating system tutorial"), "notes", "self-paced")],
 "cn": [
  ("Start here: NPTEL Computer Networks and Internet Protocol, IIT KGP", NPTEL + "106105183", "course", "12 wks"),
  ("Alternative: NPTEL Computer Networks, IIT Indore", NPTEL + "106106003", "course", "12 wks"),
  ("Notes and practice: GeeksforGeeks Computer Networks", SITE("geeksforgeeks.org", "computer network tutorial"), "notes", "self-paced")]}


def subj_key(name):
    n = name.lower()
    return next((v for k, v in KEYS if k in n), None)


def subject_path(subject):
    k = subj_key(subject)
    if k in PATHS:
        steps = PATHS[k]
    else:
        steps = [(f"NPTEL lectures: {subject}", SITE("nptel.ac.in", subject + " course"), "course", "varies"),
                 (f"freeCodeCamp: {subject}", f"https://www.freecodecamp.org/news/search/?query={q(subject)}", "course", "varies"),
                 (f"GeeksforGeeks: {subject}", SITE("geeksforgeeks.org", subject), "notes", "self-paced")]
    return [{"order": i + 1, "title": t, "url": u, "kind": kd, "time": tm} for i, (t, u, kd, tm) in enumerate(steps)]


def topic_pack(subject, topic, band, pins=None):
    k = subj_key(subject)
    main, alt = CREATORS.get(k, ("freeCodeCamp.org", "NPTEL"))
    depth = "full lecture" if band in ("weak", "untested") else "solved problems"
    video = PINNED_VIDEOS.get((k, topic.lower())) or YT(f"{main} {topic} {subject}")
    notes = TOPIC_NOTES.get((k, topic.lower())) or (f"GeeksforGeeks: {topic}", SITE("geeksforgeeks.org", f"{topic} {subject}"))
    pins = pins or {}
    pv, pn = pins.get(("video", subject.lower(), topic.lower())), pins.get(("notes", subject.lower(), topic.lower()))
    vtitle = f"{pv.title} (hand-picked)" if pv else f"{topic}: {main} ({depth})"
    if pv:
        video = pv.url
    if pn:
        notes = (f"{pn.title} (hand-picked)", pn.url)
    return {"subject": subject, "topic": topic, "band": band, "steps": [
        {"n": 1, "action": "Watch", "title": vtitle, "url": video, "mins": 25 if band != "moderate" else 15, "best": True},
        {"n": 2, "action": "Read", "title": notes[0], "url": notes[1], "mins": 15, "best": True},
        {"n": 3, "action": "Practice", "title": "Take the in-app practice test on this topic", "url": "#practice", "mins": 10, "best": True}],
        "backup": {"title": f"Backup explainer: {alt}", "url": YT(f"{alt} {topic} {subject}")}}
