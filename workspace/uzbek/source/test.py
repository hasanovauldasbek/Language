"""Exercise the standalone build in an isolated Chromium profile."""

from pathlib import Path
import re
from urllib.parse import unquote, urlsplit

from playwright.sync_api import expect, sync_playwright


APP = Path(__file__).resolve().parent.parent / "Lingua-Studio-6-Uzbek.html"
URL = "http://127.0.0.1:46287/" + APP.name


def run_diagnostic(page, *, first_wrong=False):
    answers = page.evaluate(
        """() => DATA.diagnostic.map(item => item[script][0])
        .concat((script === 'cyr' ? grammarC : grammar).map(item => item[1]))"""
    )
    page.locator("#diagstart").click()
    for index, answer in enumerate(answers):
        options = page.locator("[data-opt]")
        expect(options.first).to_be_enabled()
        choices = options.all_text_contents()
        selected = choices.index(answer)
        options.nth(1 - selected if first_wrong and index == 0 else selected).click()
        page.locator("#dn").click()
    expect(page.locator("#view .metric").first).to_have_text("29/30" if first_wrong else "30/30")
    expect(page.locator("#view .metric").last).to_have_text("10/10")


def run():
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        context = browser.new_context(viewport={"width": 1440, "height": 960})
        context.route("**/*", lambda route: (
            route.fulfill(path=APP, content_type="text/html; charset=utf-8")
            if route.request.url == URL else route.abort()
        ))
        page = context.new_page()
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))

        def tab(name):
            page.locator(f'[data-tab="{name}"]').click()

        page.goto(URL)
        expect(page.locator("[data-level]")).to_have_count(20)
        page.locator('[data-level="3"]').click()
        expect(page.locator("#lev")).to_have_value("3")
        page.reload()
        page.locator("#resume").click()
        expect(page.locator("#lev")).to_have_value("3")

        tab("diag")
        run_diagnostic(page, first_wrong=True)
        page.locator("#diagnosticdraft").fill("Matn namunasi.")
        page.locator("#adopt").click()
        expect(page.locator("#lev")).to_have_value("7")
        tab("diag")
        expect(page.locator("#diagnosticdraft")).to_have_value("Matn namunasi.")
        page.locator("#adopt").click()
        page.locator("#lev").select_option("1")
        page.locator("#draft").fill("Mashq")
        page.locator("#selfcheck").check()
        page.locator("#complete").click()
        expect(page.locator("#complete")).to_have_text("Отмечено — повторить")
        page.locator("#mode").select_option("7")
        page.locator("#editanswer").fill("hujjat")
        page.locator("#checkedit").click()
        expect(page.locator("#ef")).to_contain_text("Верно")

        tab("hand")
        for hand in ("right", "left"):
            page.locator("#handdone").check()
            page.locator("#handwhich").select_option(hand)
            page.locator("#savehand").click()
            expect(page.locator("#handdone")).not_to_be_checked()
        expect(page.get_by_role("cell", name="Правая", exact=True)).to_have_count(1)
        expect(page.get_by_role("cell", name="Левая", exact=True)).to_have_count(1)

        tab("spell")
        page.locator("#hideword").click()
        page.locator("#spanswer").fill("ошибка")
        page.locator("#checkword").click()
        expect(page.locator("#sf")).to_contain_text("Правильно")
        tab("review")
        answer = page.evaluate("activeReview")
        page.locator("#reviewanswer").fill(answer)
        page.locator("#checkreview").click()
        expect(page.locator("#rf")).to_contain_text("Следующая дата назначена")

        tab("typing")
        target = page.locator("#typingtarget").inner_text()
        page.locator("#typed").fill(target)
        page.locator("#finishtype").click()
        expect(page.locator("#acc")).to_have_text("100%")
        tab("bridge")
        page.locator("#bridgeanswer").fill(page.evaluate("current().d.model"))
        page.locator("#checkbridge").click()
        expect(page.locator("#bf")).to_contain_text("Совпадает")
        tab("lex")
        page.locator("#lexfile").set_input_files({
            "name": "sample.tsv", "mimeType": "text/plain",
            "buffer": "sinov\tсинов\nyakun\tякун".encode("utf-8"),
        })
        expect(page.locator("#lf")).to_contain_text("Импортировано 2")
        page.locator("#lexq").fill("sinov")
        page.locator("#practicelex").click()
        expect(page.locator("#spellword")).to_have_text("sinov")

        page.locator("#script").select_option("cyr")
        tab("hand")
        expect(page.get_by_role("cell", name="Правая", exact=True)).to_have_count(0)
        tab("diag")
        run_diagnostic(page)
        tab("docs")
        page.locator("#lev").select_option("20")
        expect(page.locator("#lev")).to_have_value("20")
        page.locator("#docdraft").fill("Таҳлилий ҳисобот.")
        tab("home")
        tab("docs")
        expect(page.locator("#docdraft")).to_have_value("Таҳлилий ҳисобот.")
        tab("lesson")
        for level in range(1, 21):
            page.locator("#lev").select_option(str(level))
            expect(page.locator("#view .muted").first).to_contain_text(f"Уровень {level}")
            page.locator("#unit").select_option("10")
            expect(page.locator("#view .muted").first).to_contain_text(re.compile(r"страница (9[1-9]|100)/100"))
            page.locator("#mode").select_option("9")
            expect(page.locator("#view .muted").first).to_contain_text(f"Уровень {level} · страница 100/100")

        tab("backup")
        printable = page.locator('a[href$="100p.pdf"]')
        expect(printable).to_have_count(40)
        for link in printable.all():
            path = APP.parent / unquote(urlsplit(link.get_attribute("href")).path)
            assert path.is_file(), path

        tab("home")
        page.set_viewport_size({"width": 390, "height": 844})
        assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 2")
        assert not errors, errors
        browser.close()
    print("PASS: Uzbek diagnostics, route, both hands, review, typing, scripts, drafts, and PDF links.")


if __name__ == "__main__":
    run()
