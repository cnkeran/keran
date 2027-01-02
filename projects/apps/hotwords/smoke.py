"""Run against the static directory on port 3000 with Python Playwright."""
import json
from pathlib import Path
from playwright.sync_api import sync_playwright

URL = "http://127.0.0.1:3000/"


def check(page, url, offline):
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.set_default_timeout(5000)
    if offline:
        page.context.set_offline(True)
        page.set_content(Path("index.html").read_text(encoding="utf8"))
    else:
        page.goto(url)
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    assert page.locator("article").count() == 368
    assert page.evaluate("""[...document.querySelectorAll('article .tag')].every(
        badge => /^20[0-2][0-9] 年$/.test(badge.textContent) && badge.title === '归档年份')""")
    assert page.evaluate("""new Set(words.map(w=>w.name)).size===words.length &&
        words.every(w=>w.py && w.year && w.sense && w.usage && w.topic && w.sentence)""")
    assert page.evaluate("""archive.length===357 && additions.length===72 &&
        additions.every(w=>lookup.has(w.name)) && archive.filter(w=>w.supplement).length===60 &&
        new Set(archive.map(w=>w.id)).size===357 &&
        new Set(archive.flatMap(w=>w.refs.map(r=>r[1]))).size===466 &&
        archive.filter(w=>w.status==="candidate").map(w=>w.id).join() === "W326" &&
        archive.every(w=>!w.alsoYears || (w.alsoYears.every(y=>Number.isInteger(y) && y>w.year) &&
          new Set(w.alsoYears).size===w.alsoYears.length)) &&
        archive.every(w=>w.origin && w.explanation && w.note && w.refs.length &&
          w.refs.every(r=>r[1].startsWith('https://')))""")
    # Formal entries, old short cards and retained candidates share one layout.
    assert page.evaluate("""() => {
        const ids = ['originTitle','spreadTitle','usageTitle','exampleTitle','refsTitle'];
        const fields = ['sense','origin','spread','usage','sentence'];
        for (const w of words) {
            show(w);
            const headings = [...dialog.querySelectorAll('.entry-section > h3')];
            if (headings.map(h=>h.id).join() !== ids.join() ||
                !fields.every(id => $(id).textContent.trim() && $(id).getClientRects().length) ||
                $('refs').querySelectorAll('a').length !== (w.refs || []).length ||
                dialog.scrollWidth > dialog.clientWidth) throw Error('detail layout '+(w.id || w.name));
        }
        dismiss();
        return true;
    }""") is True
    for word_id, source_count in (("W204", 3), ("W205", 4)):
        page.fill("#query", word_id)
        page.locator(".open").click()
        assert "2025年" in page.inner_text("#spread")
        assert page.locator("#refs a").count() == source_count
        page.click("#close")
    for term, early, spread in (
        ("W009", "2009年末", "2010年初"),
        ("W325", "2023年", "2025–2026年"),
    ):
        page.fill("#query", term)
        page.locator(".open").click()
        assert early in page.inner_text("#origin")
        assert spread in page.inner_text("#spread")
        assert not page.inner_text("#refs").lstrip().startswith("S3")
        page.click("#close")
    for query, expected in (
        ("豆包型人格", "豆包型人格"),
        ("dou bao xing ren ge", "豆包型人格"),
        ("不吃压力", "不吃压力／不吃压力之人"),
        ("不吃压力之人", "不吃压力／不吃压力之人"),
        ("bu chi ya li", "不吃压力／不吃压力之人"),
        ("奥德赛时期", "奥德赛时期"),
        ("ao de sai shi qi", "奥德赛时期"),
        ("手搓", "手搓／手搓××"),
        ("shou cuo", "手搓／手搓××"),
        ("先天圣体", "先天圣体／先天××圣体"),
        ("先天打工圣体", "先天圣体／先天××圣体"),
        ("xian tian sheng ti", "先天圣体／先天××圣体"),
        ("纯过日子", "纯过日子／纯过日子人"),
        ("纯过日子人", "纯过日子／纯过日子人"),
        ("chun guo ri zi", "纯过日子／纯过日子人"),
        ("废废已废废", "废废已废废／我是废废已废废"),
        ("feifeiyifeifei", "废废已废废／我是废废已废废"),
        ("djg", "大结果／拿大结果"),
        ("拿大结果", "大结果／拿大结果"),
        ("jia jun peng", "贾君鹏，你妈妈喊你回家吃饭／贾君鹏"),
        ("W318", "贾君鹏，你妈妈喊你回家吃饭／贾君鹏"),
    ):
        page.fill("#query", query)
        assert page.locator(".word").all_text_contents() == [expected]
    for term in ("覆面系", "覆面系转场", "fu mian xi", "W326"):
        page.fill("#query", term)
        assert page.locator("article").count() == 0
    for word_id, chronology, years in (
        ("W325", "2025–2026 年", ("2025", "2026")),
        ("W327", "2024年", ("2024", "2026")),
        ("W201", "2024年", ("2024", "2025")),
        ("W203", "2024年", ("2024", "2025")),
        ("W206", "2024年", ("2024", "2025")),
        ("W208", "2024年", ("2024", "2025")),
        ("W304", "2009–2010 年", ("2009", "2010")),
        ("W009", "2009–2010 年", ("2009", "2010")),
        ("W102", "2017–2018 年", ("2017", "2018")),
        ("W121", "2019–2020 年", ("2019", "2020")),
        ("W106", "2018年", ("2018", "2019")),
        ("W259", "2018年", ("2018", "2019")),
        ("W179", "2022、2024 年", ("2022", "2024")),
    ):
        page.fill("#query", word_id)
        page.select_option("#year", years[0])
        assert page.locator("article .tag").all_text_contents() == [years[0]+" 年"]
        page.locator(".open").click()
        assert page.inner_text("#meta").startswith(years[0]+" 年 · ")
        spread = page.inner_text("#spread")
        assert chronology in spread or all(y+"年" in spread for y in years)
        page.click("#close")
        for other_year in years[1:]:
            page.select_option("#year", other_year)
            assert page.locator("article").count() == 0
        page.select_option("#year", "")
    # Migrated short cards, exclusive year filtering and unchanged favorite keys.
    for term, word_id, year, old in (
        ("沙发", "W331", "2004", "2007"),
        ("潜水", "W332", "2004", "2007"),
        ("楼主", "W333", "2005", "2006"),
    ):
        page.fill("#query", term)
        page.select_option("#year", year)
        assert page.locator(".word").all_text_contents() == [term]
        assert page.locator("article .tag").all_text_contents() == [year + " 年"]
        page.locator(".open").click()
        assert page.locator("#refs a").count() >= 2
        page.click("#close")
        if page.locator(f'#year option[value="{old}"]').count():
            page.select_option("#year", old)
            assert page.locator("article").count() == 0
        else:
            assert page.evaluate("(y)=>!words.some(w=>w.status!=='candidate'&&w.year===Number(y))", old)
        page.select_option("#year", "")
        assert page.evaluate("([name,id])=>lookup.get(name)===lookup.get(id) && readList([name,id]).every(k=>k===name)", [term, word_id])
    # Later popularity does not change the canonical year or the saved key.
    for wid, term, year, later, count in (("W193", "爱你老己", "2025", "2026", 5), ("W327", "幸福者退让", "2024", "2026", 5)):
        page.fill("#query", wid)
        page.select_option("#year", year)
        assert page.locator(".word").count() == 1
        assert term in page.locator(".word").first.inner_text()
        page.locator(".open").click()
        assert page.locator("#refs a").count() == count
        assert "2026年" in page.inner_text("#spread")
        page.click("#close")
        page.select_option("#year", later)
        assert page.locator("article").count() == 0
        page.select_option("#year", "")
    # New historical terms must be discoverable under their single archive year.
    for term, word_id, year in (('顶', 'W334', '2004'), ('马甲', 'W335', '2005'), ('555', 'W336', '2005'), ('斑竹', 'W337', '2002'), ('山寨', 'W338', '2008'), ('菜鸟', 'W339', '2002'), ('AI泔水', 'W340', '2025')):
        page.fill("#query", term)
        page.select_option("#year", year)
        assert page.evaluate("([q,id,y])=>lookup.get(id).year===Number(y)", [term,word_id,year])
        assert page.locator(".word").filter(has_text=term).count() >= 1
        page.select_option("#year", "")
    # A new archive term must be searchable by title and romanization, with an intact deep link.
    for term, py, wid, count in (("低模人生", "di mo ren sheng", "W341", 3), ("你只是怕了", "ni zhi shi pa le", "W342", 3), ("懂你意思", "dong ni yi si", "W343", 6), ("嘉豪", "jia hao", "W344", 3), ("青梅牛马", "qing mei niu ma", "W345", 2), ("中国人能飞", "zhong guo ren neng fei", "W346", 3), ("你已急哭", "ni yi ji ku", "W347", 3), ("老来得己", "lao lai de ji", "W348", 2), ("咕咕嘎嘎", "gu gu ga ga", "W349", 2), ("前额叶友好", "qian e ye you hao", "W350", 3), ("同事.skill", "tong shi skill", "W351", 3), ("含人量", "han ren liang", "W352", 4), ("低皮质醇舞", "di pi zhi chun wu", "W353", 4), ("背手负鼠", "bei shou fu shu", "W354", 3), ("单字句号时代", "dan zi ju hao shi dai", "W355", 3), ("大牙膏时代", "da ya gao shi dai", "W356", 3), ("关中王来了", "guan zhong wang lai le", "W357", 3)):
        page.select_option("#year", "2026")
        for q in (term, py, wid):
            page.fill("#query", q)
            assert page.locator(".word").count() == 1
            assert term in page.locator(".word").first.inner_text()
        page.locator(".open").click()
        if not offline:
            assert page.evaluate("location.hash") == "#" + wid
        assert page.locator("#refs a").count() == count
        if wid == "W343":
            assert "2023年7月" in page.inner_text("#origin") and "原弹幕画面尚未复核" in page.inner_text("#origin")
        page.click("#close")
        page.select_option("#year", "2025")
        assert page.locator("article").count() == 0
        page.select_option("#year", "")
    for text in ("显眼包", "xian yan bao", "XYB", "ＸＹＢ", "显眼宝"):
        page.fill("#query", text)
        assert page.locator(".word").first.inner_text() == "显眼包"
    page.locator(".open").first.click()
    assert page.inner_text("#title") == "显眼包"
    page.click("#save")
    if not offline:
        page.reload()
        assert page.inner_text("#title") == "显眼包"
        page.click("#copy")
        page.wait_for_selector("#copied:not(:empty)")
    page.locator("#related button").first.click()
    assert page.inner_text("#title") != "显眼包"
    page.keyboard.press("Escape")
    if not offline:
        page.reload()
        assert not page.is_visible("dialog")
    page.click("nav button:last-child")
    assert page.locator(".word").all_text_contents() == ["显眼包"]
    with page.expect_download() as info:
        page.click("#export")
    data = info.value.path().read_bytes()
    assert json.loads(data) == ["显眼包"]
    page.click(".star")
    assert page.is_disabled("#random")
    for buf in (b"not JSON", data, data):
        page.set_input_files("#file", {"name":"save.json","mimeType":"application/json","buffer":buf})
        page.wait_for_function("!document.getElementById('file').value")
        if buf != data:
            page.wait_for_selector("#notice:text('无法识别')")
            assert page.is_disabled("#export")
        else:
            page.wait_for_selector(".star")
            assert page.locator(".word").all_text_contents() == ["显眼包"]
    page.click("nav button:nth-child(2)")
    assert page.locator(".year").count() == 23
    for option in page.locator("#year option").all()[1:]:
        year = option.get_attribute("value")
        page.select_option("#year", year)
        assert page.locator("article").count() > 0
        assert all(tag == year+" 年" for tag in page.locator("article .tag").all_text_contents())
        assert page.locator("h3.year").all_text_contents() == [year+" 年"]
    page.select_option("#year", "2010")
    page.fill("#query", "W001")
    page.click("#random")
    assert page.inner_text("#title") == "给力／不给力"
    assert page.locator("#refs a").count() > 0
    assert "漫画日和" in page.inner_text("#origin")
    page.click("#close")
    page.fill("#query", "abc123")
    assert page.is_visible("#reset") and page.is_disabled("#random")
    page.click("#clearFilters")
    assert page.locator("article").count() == 368
    page.select_option("#year", "2026")
    assert page.locator("article").count() == 37
    for alias, title in (("低熵体朋友", "低熵体朋友／低熵体"), ("厉娜体", "画地为牢文学／厉娜体／我画地为牢啊厉娜")):
        page.fill("#query", alias)
        assert page.locator(".word").all_text_contents() == [title]
        page.locator("article .open").click()
        assert page.inner_text("#meta").startswith("2026 年 · ")
        assert page.locator("#refs a").count() >= 2
        page.click("#close")
    for term in ("严肃品鉴", "严肃学习", "严肃体"):
        page.fill("#query", term)
        assert page.locator(".word").all_text_contents() == ["严肃××／严肃品鉴／严肃XX"]
    page.click("#clearFilters")
    page.fill("#query", "蓬松的头发")
    assert "淡黄的长裙" in page.locator(".word").first.inner_text()
    page.click("nav button:first-child")
    assert not page.is_checked("#fullText")
    page.fill("#query", "给力")
    assert page.locator(".word").all_text_contents() == ["给力／不给力"]
    page.click(".open")
    assert page.locator("#related button").all_text_contents() == ["奥利给"]
    page.click("#close")
    page.check("#fullText")
    assert page.locator(".word").all_text_contents() == ["给力／不给力", "奥利给"]
    page.fill("#query", "登顶微博热词榜")
    assert page.locator("article").count() == 0
    page.fill("#query", "民间中文配音")
    assert "给力／不给力" in page.locator(".word").all_text_contents()
    page.uncheck("#fullText")
    assert page.locator("article").count() == 0
    page.fill("#query", "W147")
    page.locator(".open").first.click()
    assert page.inner_text("#title") == "退！退！退！"
    assert page.locator("dialog").evaluate("d => d.scrollWidth<=d.clientWidth")
    page.click("#close")
    if not offline:
        page.goto(url+"#给力")
        page.wait_for_selector("dialog[open]")
        assert page.inner_text("#title") == "给力／不给力"
    if not offline:
        page.goto(url+"#W319")
        page.wait_for_selector("dialog[open]")
        assert page.inner_text("#title") == "纯过日子／纯过日子人"
    if not offline:
        page.goto(url+"#W321")
        page.wait_for_selector("dialog[open]")
        assert page.inner_text("#title") == "先天圣体／先天××圣体"
        assert page.locator("#refs a").count() == 2
    if not offline:
        page.goto(url+"#W324")
        page.wait_for_selector("dialog[open]")
        assert page.inner_text("#title") == "奥德赛时期"
    if not offline:
        page.goto(url+"#W326")
        page.wait_for_selector("dialog[open]")
        assert "待观察 · 未正式收录" in page.inner_text("#meta")
        page.click("#save")
        page.click("#close")
        page.click("nav button:last-child")
        assert "覆面系／覆面系转场" in page.locator(".word").all_text_contents()
        assert page.locator("article", has_text="覆面系／覆面系转场").locator(".tag").inner_text() == "待观察"
        page.reload()
        page.click("nav button:last-child")
        assert "覆面系／覆面系转场" in page.locator(".word").all_text_contents()
    assert not errors, errors


if __name__ == "__main__":
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path="/usr/bin/chromium")
        for width, height, offline in [(1440,920,False),(390,844,False),(320,640,True)]:
            page = browser.new_page(viewport={"width":width,"height":height})
            check(page, URL, offline)
            page.close()
            print(width, "offline" if offline else "HTTP", "passed")
        browser.close()
