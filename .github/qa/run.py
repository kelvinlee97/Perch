import base64, json, os, re, subprocess, time, uuid

HOME = "/tmp/perch-qa-home"
DATA = f"{HOME}/Library/Application Support/Perch"
BIN = os.path.abspath("release/Perch.app/Contents/MacOS/Perch")
DOMAIN = "com.example.perch.qa"
SHOTS = "/tmp/shots"
EPOCH_2001 = 978307200
os.makedirs(SHOTS, exist_ok=True)
app = None


def sh(*args, check=False):
    return subprocess.run(args, capture_output=True, text=True, check=check, timeout=60).stdout.strip()


def ui(*args):
    return sh("/tmp/ui", *map(str, args))


def seed(tasks):
    """tasks: list of (title, seconds from now or None, status)."""
    os.makedirs(DATA, exist_ok=True)
    now = time.time() - EPOCH_2001
    rows = []
    for index, (title, offset, status) in enumerate(tasks):
        row = {"id": str(uuid.uuid4()).upper(), "title": title, "createdAt": now - 1000 + index, "status": {status: {}}}
        if offset is not None:
            row["reminderAt"] = now + offset
        rows.append(row)
    json.dump(rows, open(f"{DATA}/tasks.json", "w"))


def tasks():
    try:
        return [(t["title"], next(iter(t["status"])), t.get("reminderAt")) for t in json.load(open(f"{DATA}/tasks.json"))]
    except FileNotFoundError:
        return []


def brief():
    return [(title, status, None if at is None else round(at - (time.time() - EPOCH_2001))) for title, status, at in tasks()]


def start():
    global app
    app = subprocess.Popen([BIN, "-AppleLanguages", "(zh-Hans)"], env={**os.environ, "CFFIXED_USER_HOME": HOME},
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(3)


def stop():
    if app and app.poll() is None:
        app.terminate()
        app.wait(timeout=10)
    time.sleep(1)


def dump():
    return ui("dump", app.pid)


def find(pattern, occurrence=0):
    hits = []
    for line in dump().splitlines():
        match = re.match(r"\s*(\S+) \[(.*)\] (-?\d+),(-?\d+)$", line)
        if match and re.search(pattern, f"{match[1]} {match[2]}"):
            hits.append((int(match[3]), int(match[4])))
    return hits[occurrence] if len(hits) > occurrence else None


def click(pattern, occurrence=0):
    point = find(pattern, occurrence)
    print(f"  click {pattern!r} #{occurrence} -> {point}")
    if point:
        ui("click", *point)
        time.sleep(1)
    return point is not None


def key(code, command=True):
    ui("key", code, *(["cmd"] if command else []))
    time.sleep(1)


def shot(name):
    path = f"{SHOTS}/{name}.png"
    sh("screencapture", "-x", path)
    print(f"  screenshot {name}: {os.path.exists(path)}")


def show(title):
    print(f"--- {title}")
    print(dump())


def section(title):
    print(f"\n=================== {title}")


def scenario(function):
    section(function.__doc__)
    try:
        function()
    except Exception as error:
        print("ERROR", type(error).__name__, error)
    finally:
        stop()


def first_launch():
    """1 first launch, bird position, focus"""
    subprocess.run(["rm", "-rf", HOME])
    subprocess.run(["defaults", "delete", DOMAIN], capture_output=True)
    print("screen w h visibleMinY visibleMaxX:", ui("screen"), "AX trusted:", ui("trusted"))
    sh("open", "-a", "TextEdit")
    time.sleep(3)
    print("front before:", ui("front"))
    start()
    print("front with onboarding:", ui("front"))
    show("onboarding")
    shot("01-onboarding")
    click(r"AXButton 开始使用")
    stop()
    sh("open", "-a", "TextEdit")
    time.sleep(2)
    print("front before relaunch:", ui("front"))
    start()
    print("front after relaunch:", ui("front"))
    print("app windows x y w h:", ui("windows", app.pid))
    shot("02-bird")


def capture():
    """2 capture by bird click and cmd-N, persistence"""
    seed([])
    start()
    x, y, w, h = map(int, ui("windows", app.pid).splitlines()[-1].split())
    ui("click", x + w // 2, y + h // 2)
    time.sleep(2)
    show("after clicking bird")
    ui("type", "点小鸟新建")
    key(36, False)
    print("tasks:", brief())
    key(13)  # cmd-W
    print("windows after cmd-W:", ui("windows", app.pid))
    ui("click", x + w // 2, y + h // 2)
    time.sleep(1)
    key(45)  # cmd-N
    ui("type", "快捷键新建")
    key(36, False)
    print("tasks:", brief())
    stop()
    start()
    print("tasks after relaunch:", brief())
    key(45)
    shot("03-capture")


def open_workspace():
    x, y, w, h = map(int, ui("windows", app.pid).splitlines()[-1].split())
    ui("click", x + w // 2, y + h // 2)
    time.sleep(2)


def lifecycle():
    """3 inbox, today, completed, restore, delete with confirm"""
    seed([("生命周期", None, "inbox")])
    start()
    open_workspace()
    key(18)  # cmd-1
    show("inbox")
    click(r"AXButton .*完成待办")
    print("after complete:", brief())
    key(20)  # cmd-3
    show("completed")
    click(r"AXButton .*恢复")
    print("after restore:", brief())
    key(18)
    click(r"AXButton .*待办操作")
    show("row menu")
    click(r"AXMenuItem 今晚")
    print("after schedule tonight:", brief())
    key(19)  # cmd-2
    show("today")
    click(r"AXButton .*待办操作")
    click(r"AXMenuItem 删除")
    show("delete confirmation")
    shot("04-delete-confirm")
    click(r"AXButton 取消")
    print("after cancel:", brief())
    click(r"AXButton .*待办操作")
    click(r"AXMenuItem 删除")
    click(r"AXButton 删除$")
    print("after confirm:", brief())


def queue():
    """4 one reminder at a time, order and count"""
    seed([("第一条", 12, "today"), ("第二条", 14, "today"), ("第三条", 16, "today")])
    start()
    print("windows before due:", ui("windows", app.pid))
    time.sleep(16)
    print("windows after due:", ui("windows", app.pid))
    show("reminder card")
    shot("05-reminder-card")


def card_actions():
    """5 reminder card: complete, 10 minutes, tonight, tomorrow, delete"""
    for name, label in [("complete", None), ("ten", "10 分钟"), ("tonight", "今晚"), ("tomorrow", "明天"), ("delete", "删除")]:
        print(f"-- action {name}")
        seed([(f"卡片-{name}", -60, "today")])
        start()
        if label is None:
            click(rf"AXButton 卡片-{name}")
        else:
            click(r"AXButton 稍后")
            if name == "ten":
                show("card menu")
            click(rf"AXMenuItem {label}")
            if name == "delete":
                show("card delete confirmation")
                click(r"AXButton 删除$")
        print("tasks:", brief(), "local time:", time.strftime("%H:%M %Z"))
        print("windows:", ui("windows", app.pid))
        stop()


def later():
    """6 Later group and today count"""
    seed([("今天到期", -60, "today"), ("三天后", 3 * 86400, "today")])
    start()
    open_workspace()
    key(19)
    show("today with later")
    shot("06-later")


def motion():
    """7 reduce motion"""
    seed([])
    for enabled in (False, True):
        sh("defaults", "write", "com.apple.universalaccess", "reduceMotion", "-bool", str(enabled).lower())
        time.sleep(2)
        print("requested", enabled, "system reports", ui("reducemotion"))
        start()
        x, y, w, h = map(int, ui("windows", app.pid).splitlines()[-1].split())
        frames = []
        for index in range(4):
            path = f"{SHOTS}/motion-{enabled}-{index}.png"
            sh("screencapture", "-x", f"-R{x},{y},{w},{h}", path)
            frames.append(open(path, "rb").read())
            time.sleep(0.37)
        print("distinct bird frames:", len(set(frames)))
        stop()
    sh("defaults", "write", "com.apple.universalaccess", "reduceMotion", "-bool", "false")


def pause():
    """8 pause reminders"""
    seed([("暂停时到期", 8, "today")])
    start()
    open_workspace()
    click(r"AXMenuItem 暂停提醒")
    sh("osascript", "-e", 'tell application "System Events" to tell (first process whose unix id is %d) to click menu item "暂停提醒" of menu 1 of menu bar item 1 of menu bar 1' % app.pid)
    time.sleep(1)
    print("paused pref:", sh("defaults", "read", DOMAIN, "remindersPaused"))
    time.sleep(9)
    print("windows after due while paused:", ui("windows", app.pid))
    key(45)
    ui("type", "暂停时新建")
    key(36, False)
    print("tasks:", brief())
    sh("defaults", "write", DOMAIN, "remindersPaused", "-bool", "false")


def shortcuts():
    """9 shortcuts cmd-1 2 3 W comma"""
    seed([("x", None, "inbox")])
    start()
    open_workspace()
    for code, name in [(19, "cmd-2"), (20, "cmd-3"), (18, "cmd-1")]:
        key(code)
        print(name, [line.strip() for line in dump().splitlines() if "AXStaticText" in line][:4])
    key(43)  # cmd-,
    print("windows after cmd-,:", ui("windows", app.pid))
    shot("07-settings")
    key(13)
    print("windows after cmd-W:", ui("windows", app.pid))


for step in (first_launch, capture, lifecycle, queue, card_actions, later, motion, pause, shortcuts):
    scenario(step)

section("screenshots")
for name in sorted(os.listdir(SHOTS)):
    if name.startswith("motion"):
        continue
    small = f"/tmp/{name[:-4]}.jpg"
    sh("sips", "-Z", "1100", "-s", "format", "jpeg", "-s", "formatOptions", "60", f"{SHOTS}/{name}", "--out", small)
    print(f"SHOT {name[:-4]} {base64.b64encode(open(small, 'rb').read()).decode()}")
