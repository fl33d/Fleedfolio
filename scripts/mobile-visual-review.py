"""Read-only visual smoke checks against the branch's actual local React app.

The test creates only local browser storage; it never publishes a portfolio.
Run against `pnpm dev --host 127.0.0.1` on the review branch.
"""
from __future__ import annotations
import os
import json
from pathlib import Path
import shutil
from playwright.sync_api import sync_playwright

BASE = os.environ.get("FLEED_TEST_BASE", "http://127.0.0.1:3000")
OUT = Path("visual-review")
OUT.mkdir(exist_ok=True)

chrome = shutil.which("google-chrome") or shutil.which("google-chrome-stable") or shutil.which("chromium")
if not chrome:
    raise RuntimeError("No browser executable found on this runner")

with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=chrome, headless=True, args=["--no-sandbox"])
    for width, height in ((320, 720), (390, 844), (768, 1024), (1440, 900)):
        context = browser.new_context(
            viewport={"width": width, "height": height},
            device_scale_factor=1,
            is_mobile=(width <= 390),
            has_touch=(width <= 390),
        )
        page = context.new_page()
        errors = []
        page.on("pageerror", lambda exc: errors.append(str(exc)))
        page.goto(BASE, wait_until="domcontentloaded", timeout=45000)
        page.locator(".dock").wait_for(state="visible", timeout=30000)
        # With SSR+Vite the dock may be visible before the React hydration
        # handlers have loaded. Wait for network quiescence before clicking.
        page.wait_for_load_state("networkidle", timeout=30000)
        page.wait_for_timeout(700)
        assert not page.locator(".pf-mono-badge").count(), "Decorative badge has returned"
        assert page.locator(".pf-nav").count() == 0, "Portfolio top navigation has returned"
        assert page.locator(".pf-canvas-start").count() == 0, "Extra header caption has returned"
        assert page.get_by_role("button", name="Edit portfolio").count() == 1
        assert page.get_by_role("button", name="Preview portfolio").count() == 1
        assert page.get_by_role("button", name="Add an element").count() == 1
        assert page.get_by_role("button", name="Publish portfolio").count() == 1
        # Add and Customise should share one control recipe, while Add stays compact.
        controls = page.evaluate("""() => {
          const add=document.querySelector('.dock .el-trigger');
          const customise=document.querySelector('.dock .cz-trigger:not(.el-trigger)');
          if(!add || !customise) return null;
          const props=['borderRadius','borderColor','backgroundColor','color','fontFamily','fontSize','fontWeight'];
          const read=el=>{const s=getComputedStyle(el),r=el.getBoundingClientRect();
            return {styles:Object.fromEntries(props.map(k=>[k,s[k]])),width:r.width,height:r.height};};
          return {add:read(add),customise:read(customise)};
        }""")
        assert controls, "Both dock controls must be present"
        assert controls["add"]["styles"] == controls["customise"]["styles"], f"Add and Customise have diverged visually: {controls}"
        expected_height = 44 if width <= 640 else 40
        assert abs(controls["add"]["height"]-expected_height) <= 1, f"Add control size changed: {controls}"
        assert page.locator(".dock-morph-mark").count() == 0, "Detached mode dot has returned"
        assert page.locator(".dock .el-trigger svg").count() == 1, "Add should use a proper block-library icon"
        if width <= 390:
            assert page.locator(".dock .dock-action-label:visible").count() == 0, "Mobile toolbar has text labels"
            assert page.locator(".dock .dock-help:visible,.dock .dock-reset:visible,.dock .dock-cv:visible").count() == 0
            assert page.locator(".mode-edit .pf-nav:visible").count() == 0
        scroll_width = page.evaluate("document.documentElement.scrollWidth")
        assert scroll_width <= width + 2, f"Horizontal overflow {scroll_width}px at viewport {width}px"
        page.screenshot(path=str(OUT / f"home-{width}.png"))
        print(f"PASS initial viewport {width} — no page errors yet, no horizontal overflow")

        # Hide and restore the dock as a fluid, persistent glass surface.
        page.get_by_role("button", name="Hide editor dock").click()
        page.locator(".dock").wait_for(state="hidden", timeout=2500)
        reopen = page.get_by_role("button", name="Show editor dock")
        reopen.wait_for(state="visible", timeout=2500)
        reopen_metrics = reopen.evaluate("""el => {
          const s=getComputedStyle(el), r=el.getBoundingClientRect();
          const blur=s.backdropFilter && s.backdropFilter !== 'none' ? s.backdropFilter :
                      (s.webkitBackdropFilter && s.webkitBackdropFilter !== 'none' ? s.webkitBackdropFilter : 'none');
          return {blur, radius:s.borderRadius, border:s.borderColor, bg:s.backgroundColor,
                  centered:Math.abs((r.left+r.width/2)-innerWidth/2)<2,
                  blurSupported:CSS.supports('backdrop-filter','blur(1px)') || CSS.supports('-webkit-backdrop-filter','blur(1px)'),
                  reducedTransparency:matchMedia('(prefers-reduced-transparency: reduce)').matches};
        }""")
        if reopen_metrics["reducedTransparency"]:
            assert reopen_metrics["blur"] == "none", f"Reduced-transparency preference was ignored: {reopen_metrics}"
            assert reopen_metrics["bg"] == "rgb(17, 17, 20)", f"Reduced-transparency fallback is not opaque: {reopen_metrics}"
        elif reopen_metrics["blurSupported"]:
            assert "blur(" in reopen_metrics["blur"], f"Show tools has no frosted material: {reopen_metrics}"
        else:
            assert reopen_metrics["blur"] == "none", f"Unsupported browser reported an unexpected blur value: {reopen_metrics}"
            assert reopen_metrics["bg"] == "rgb(25, 25, 29)", f"Unsupported-browser fallback is not opaque: {reopen_metrics}"
        assert reopen_metrics["radius"] == "21px", f"Show tools does not share dock geometry: {reopen_metrics}"
        assert reopen_metrics["centered"], f"Show tools is not centred like the dock: {reopen_metrics}"
        assert page.locator(".dock-reopen-mark").count() == 0, "Detached decorative mark has returned"
        page.screenshot(path=str(OUT / f"dock-hidden-{width}.png"))
        reopen.click()
        page.locator(".dock").wait_for(state="visible", timeout=2500)
        page.wait_for_timeout(380)
        assert page.locator(".dock-reopen.is-visible").count() == 0, "Show tools remained visible after reopening"
        assert page.get_by_role("button", name="Hide editor dock").count() == 1
        print(f"PASS fluid dock hide/restore and matching glass control at {width}")

        # Verify the publish-success label uses interface typography, not mono metadata.
        share_type = page.evaluate("""() => {
          const node=document.createElement('div');
          node.className='share-kicker';
          document.body.append(node);
          const s=getComputedStyle(node);
          const result={family:s.fontFamily,size:s.fontSize,weight:s.fontWeight,tracking:s.letterSpacing,transform:s.textTransform};
          node.remove();
          return result;
        }""")
        assert "Instrument Sans" in share_type["family"], f"Publish success label font changed unexpectedly: {share_type}"
        assert share_type["transform"] == "none", f"Publish success label is still shouty metadata: {share_type}"

        # The overlay MUST be outside the blurred dock, inside the app layer.
        # Test the actual DOM/backdrop roots, not just CSS property presence.
        page.get_by_role("button", name="Customise your portfolio").click()
        panel = page.get_by_role("dialog", name="Customise")
        panel.wait_for(state="visible", timeout=7500)
        sheet = panel.evaluate("""el => {
          const dock=document.querySelector('.dock.chrome');
          const host=document.querySelector('#fleed-overlay-root');
          const d=dock.getBoundingClientRect(),r=el.getBoundingClientRect();
          const s=getComputedStyle(el),ds=getComputedStyle(dock);
          return {
            inHost:host.contains(el),
            insideDock:dock.contains(el),
            panelBlur:s.backdropFilter || s.webkitBackdropFilter,
            dockBlur:ds.backdropFilter || ds.webkitBackdropFilter,
            background:s.backgroundColor,
            panelRadius:s.borderRadius,
            panelBorder:s.borderColor,
            panelShadow:s.boxShadow,
            left:r.left,right:r.right,top:r.top,bottom:r.bottom,
            dockTop:d.top
          };
        }""")
        assert sheet["inHost"] and not sheet["insideDock"], f"Nested Safari backdrop roots: {sheet}"
        assert "blur(" in sheet["panelBlur"] and "blur(" in sheet["dockBlur"], f"Glass filter missing: {sheet}"
        assert sheet["background"].startswith("rgba("), f"Customise is opaque: {sheet}"
        assert sheet["left"] >= -2 and sheet["right"] <= width+2, f"Panel overflows width: {sheet}"
        assert sheet["top"] >= -2 and sheet["bottom"] <= height+2, f"Panel overflows height: {sheet}"
        assert sheet["bottom"] <= sheet["dockTop"]+2, f"Panel overlaps dock: {sheet}"
        page.wait_for_timeout(200)
        page.screenshot(path=str(OUT / f"customise-portal-{width}.png"))
        page.keyboard.press("Escape")
        assert panel.count()==0, f"Escape did not dismiss Customise at {width}"
        assert page.get_by_role("button", name="Customise your portfolio").get_attribute("aria-expanded")=="false"
        print(f"PASS independent glass surfaces, Escape and positioning at {width}")

        if width in (320, 390):
            page.get_by_role("button", name="Add an element").click()
            panel = page.get_by_role("dialog", name="Add to your portfolio")
            try:
                panel.wait_for(state="visible", timeout=7500)
            except Exception:
                page.screenshot(path=str(OUT / f"shelf-open-failure-{width}.png"))
                expanded = page.get_by_role("button", name="Add an element").get_attribute("aria-expanded")
                raise AssertionError(f"Library did not open: aria-expanded={expanded}; errors={errors}")
            bounds = panel.bounding_box()
            assert bounds, "Library is not laid out"
            assert bounds["x"] >= -2 and bounds["x"] + bounds["width"] <= width + 2, f"Library outside viewport: {bounds}"
            # Capture after the same sheet entrance animation has settled.
            panel.evaluate("async el => { await Promise.all(el.getAnimations().map(a => a.finished)); }")
            add_surface = panel.evaluate("el => { const s=getComputedStyle(el); return {background:s.backgroundColor,blur:s.backdropFilter || s.webkitBackdropFilter,opacity:s.opacity,radius:s.borderRadius,border:s.borderColor,shadow:s.boxShadow}; }")
            assert add_surface["opacity"] == "1", f"Add sheet screenshot captured before entrance completed: {add_surface}"
            assert add_surface["background"] == sheet["background"], f"Add and Customise backgrounds differ: Add={add_surface}; Customise={sheet}"
            assert add_surface["blur"] == sheet["panelBlur"], f"Add and Customise backdrop blur differs: Add={add_surface}; Customise={sheet}"
            assert add_surface["radius"] == sheet["panelRadius"], f"Add and Customise corner radii differ: Add={add_surface}; Customise={sheet}"
            assert add_surface["border"] == sheet["panelBorder"], f"Add and Customise borders differ: Add={add_surface}; Customise={sheet}"
            assert add_surface["shadow"] == sheet["panelShadow"], f"Add and Customise shadows differ: Add={add_surface}; Customise={sheet}"
            page.screenshot(path=str(OUT / f"shelf-{width}.png"))
            panel.locator("input[type=search]").fill("Freeform")
            assert panel.locator(".el-option-action:visible").count() == 1
            panel.locator(".el-option-action").first.click()
            assert page.locator("[id^=section-]").count() >= 1, "Freeform section did not get added"
            name = page.get_by_role("textbox", name="Name")
            name.fill("Mobile QA")
            page.wait_for_function("JSON.parse(localStorage.getItem('blank:draft') || '{}').name === 'Mobile QA'", timeout=10000)
            page.reload(wait_until="domcontentloaded")
            page.locator(".dock").wait_for(state="visible")
            page.wait_for_function("document.querySelector('textarea[aria-label=Name]')?.value === 'Mobile QA'", timeout=12000)
            assert page.locator("[id^=section-]").count() >= 1, "New block not persisted"
            # New creative blocks use the very same editor and save path.
            page.get_by_role("button", name="Add an element").click()
            panel = page.get_by_role("dialog", name="Add to your portfolio")
            panel.locator("input[type=search]").fill("Statement")
            panel.locator(".el-option-action").first.click()
            assert page.locator(".pf-narrative-statement").count() == 1, "Statement element not inserted"
            page.get_by_role("button", name="Add an element").click()
            panel = page.get_by_role("dialog", name="Add to your portfolio")
            panel.locator("input[type=search]").fill("Feature story")
            panel.locator(".el-option-action").first.click()
            assert page.locator(".pf-narrative-feature").count() == 1, "Feature story not inserted"
            page.wait_for_function("JSON.parse(localStorage.getItem('blank:draft')).extras.length >= 3",timeout=12000)
            page.screenshot(path=str(OUT / f"narrative-elements-{width}.png"))
            print(f"PASS mobile shelf, two new narrative elements, editing and reload at {width}")

        if width == 390:
            # Import suggestions are deliberately opt-in, and this mock keeps
            # a user profile and rate limits out of the CI environment.
            repos = [
                {"owner":{"login":"demoauthor"},"language":"Python","fork":False,"archived":False},
                {"owner":{"login":"demoauthor"},"language":"TypeScript","fork":False,"archived":False},
                {"owner":{"login":"demoauthor"},"language":"Rust","fork":False,"archived":False},
                {"owner":{"login":"demoauthor"},"language":"Python","fork":False,"archived":False},
                {"owner":{"login":"demoauthor"},"language":"Go","fork":True,"archived":False},
                {"owner":{"login":"another"},"language":"Ruby","fork":False,"archived":False}
            ]
            page.route("**/users/demoauthor/repos?**",
                lambda route: route.fulfill(
                    status=200,content_type="application/json",body=json.dumps(repos)
                ))
            page.get_by_role("button", name="Import languages or browse suggestions").click()
            page.get_by_role("textbox", name="GitHub username").fill("demoauthor")
            page.get_by_role("button", name="Find languages").click()
            add_import = page.get_by_role("button", name="Add 3 new languages")
            add_import.wait_for(state="visible", timeout=12000)
            add_import.click()
            page.locator(".pf-reel-preview .pf-skill-reel.is-moving").wait_for(state="visible")
            assert page.locator(".pf-reel-preview .pf-reel-badge").count() == 6
            skills = page.evaluate("JSON.parse(localStorage.getItem('blank:draft')).skills")
            assert skills == ["Python","Rust","TypeScript"], f"Unexpected imported languages: {skills}"
            icon_hrefs = page.locator(".pf-reel-preview .pf-language-icon use").evaluate_all(
                "(els) => els.map(el=>el.getAttribute('href'))"
            )
            assert len(icon_hrefs) >= 3, f"Missing local SVG language icons: {icon_hrefs}"
            assert any("lang-python" in (x or "") for x in icon_hrefs)
            sprite = context.request.get(BASE + "/icons/languages-core.svg")
            assert sprite.status == 200 and 'id="lang-python"' in sprite.text(), "Local Devicon symbols unavailable"
            page.screenshot(path=str(OUT / "skills-editor-390.png"))
            page.get_by_role("button", name="Preview portfolio").click()
            rail = page.locator(".pf-skills .pf-skill-reel.is-moving")
            rail.wait_for(state="visible")
            rail.screenshot(path=str(OUT / "skills-visitor-390.png"))
            # New skills presentation is independent from the chosen
            # expression and keeps exactly the original language data.
            page.get_by_role("button", name="Customise your portfolio").click()
            page.get_by_role("tab", name="Fine tune").click()
            page.get_by_role("button", name="Cards", exact=True).click()
            page.get_by_role("button", name="Logos", exact=True).click()
            page.get_by_role("button", name="Customise your portfolio").click()
            assert page.locator(".pf-skills .pf-skill-reel.is-grid").count()==1
            assert page.locator(".pf-skills .pf-reel-badge").count()==3
            assert page.locator(".pf-skills .pf-language-icon").count()==3
            assert page.locator(".pf-skills .pf-reel-name").count()==0
            page.screenshot(path=str(OUT / "skills-grid-logos-390.png"))
            page.get_by_role("button", name="Customise your portfolio").click()
            page.get_by_role("tab", name="Fine tune").click()
            page.get_by_role("button", name="List", exact=True).click()
            page.get_by_role("button", name="Names", exact=True).click()
            page.get_by_role("button", name="Customise your portfolio").click()
            assert page.locator(".pf-skills .pf-skill-reel.is-list").count()==1
            assert page.locator(".pf-skills .pf-language-icon").count()==0
            assert page.locator(".pf-skills .pf-reel-name").count()==3
            page.screenshot(path=str(OUT / "skills-list-text-390.png"))
            assert page.evaluate("document.documentElement.scrollWidth") <= width + 2
            page.get_by_role("button", name="Customise your portfolio").click()
            page.get_by_role("tab", name="Fine tune").click()
            page.get_by_role("button", name="Flow", exact=True).click()
            page.get_by_role("button", name="Logo + name", exact=True).click()
            page.get_by_role("button", name="Customise your portfolio").click()
            assert page.locator(".pf-skills .pf-skill-reel.is-moving").count()==1
            assert page.evaluate("JSON.parse(localStorage.getItem('blank:draft')).skills") == ["Python","Rust","TypeScript"]
            page.emulate_media(reduced_motion="reduce")
            assert page.locator(".pf-skills .pf-reel-track").evaluate(
                "(e)=>getComputedStyle(e).animationName"
            ) == "none", "Reduced-motion preference ignored"
            assert page.evaluate("document.documentElement.scrollWidth") <= width + 2
            print("PASS mocked GitHub language import, published-look rail and reduced motion")


        if width == 1440:
            page.get_by_role("textbox", name="Name").fill("Alex Morgan")
            page.locator(".pf-role textarea").fill("Creative engineer")
            page.get_by_role("textbox", name="Tagline").fill("Making digital things worth feeling.")
            page.get_by_role("button", name="Customise your portfolio").click()
            looks = {
                "classic":"Original", "editorial":"Editorial",
                "glass":"Liquid", "brutal":"Brutal",
                "aero":"Aero", "print":"Print",
                "neo":"Digital", "playful":"Playground",
            }
            for look,label in looks.items():
                page.get_by_role("button", name=label + " expression").click()
                assert page.locator(".app").get_attribute("data-look") == look
                assert page.get_by_role("textbox", name="Name").input_value() == "Alex Morgan", "Look switch erased content"
                assert page.evaluate("document.documentElement.scrollWidth") <= width + 2, f"Overflow in {look}"
                page.get_by_role("button", name="Customise your portfolio").click()
                page.wait_for_timeout(220)
                page.screenshot(path=str(OUT / f"look-{look}-1440.png"))
                page.get_by_role("button", name="Customise your portfolio").click()
            # Independently compose project display, whitespace and corner language.
            project = page.get_by_placeholder("Project title").first
            project.fill("A project with presence")
            page.get_by_role("tab", name="Fine tune").click()
            page.get_by_role("button", name="Gallery", exact=True).click()
            assert page.locator(".app").get_attribute("data-work-layout") == "grid"
            assert page.locator(".pf-works").evaluate("(el)=>getComputedStyle(el).display") == "grid"
            page.get_by_role("button", name="Customise your portfolio").click()
            page.screenshot(path=str(OUT / "work-gallery-1440.png"))
            page.get_by_role("button", name="Customise your portfolio").click()
            page.get_by_role("button", name="Showcase", exact=True).click()
            assert page.locator(".app").get_attribute("data-work-layout") == "spotlight"
            page.locator(".cz-advanced > summary").click()
            page.get_by_role("button", name="Open", exact=True).click()
            assert page.locator(".app").get_attribute("data-spacing") == "airy"
            page.get_by_role("button", name="Round", exact=True).click()
            assert page.locator(".app").get_attribute("data-corners") == "round"
            page.get_by_role("button", name="Customise your portfolio").click()
            page.screenshot(path=str(OUT / "work-showcase-1440.png"))
            assert page.get_by_role("textbox", name="Name").input_value() == "Alex Morgan"
            print("PASS eight looks, three composition controls, retained content, and horizontal overflow checks")

        # Alignment is an independent choice and must work in every
        # expression, whether someone is typing or viewing a published page.
        page.get_by_role("button", name="Edit portfolio").click()
        page.locator(".pf-name textarea").fill("Alexandra Victoria Montrose")
        page.locator(".pf-role textarea").fill("Creative engineer and storyteller")
        page.locator(".pf-tagline textarea").fill("Thoughtful design that feels like something.")
        page.get_by_role("button", name="Customise your portfolio").click()
        page.get_by_role("tab", name="Fine tune").click()
        advanced = page.locator(".cz-advanced")
        if not advanced.get_attribute("open"):
            advanced.locator("summary").click()
        page.get_by_role("button", name="Centre", exact=True).click()
        assert page.locator(".portfolio").get_attribute("data-align") == "center"
        page.get_by_role("tab", name="Feel").click()

        for look,label in [
            ("classic","Original"),("editorial","Editorial"),
            ("glass","Liquid"),("brutal","Brutal"),
            ("aero","Aero"),("print","Print"),
            ("neo","Digital"),("playful","Playground")
        ]:
            page.get_by_role("button", name=label + " expression").click()
            assert page.locator(".app").get_attribute("data-look") == look
            assert page.locator(".pf-name textarea").input_value() == "Alexandra Victoria Montrose"
            # Fonts can load asynchronously after the expression switches.
            # The fields must settle into their new computed metrics promptly.
            page.wait_for_timeout(130)
            for field in (".pf-name textarea",".pf-role textarea",".pf-tagline textarea"):
                metrics = page.locator(field).evaluate("""el => ({
                    scroll:el.scrollHeight, client:el.clientHeight,
                    align:getComputedStyle(el).textAlign,
                    lineHeight:parseFloat(getComputedStyle(el).lineHeight),
                    fontSize:parseFloat(getComputedStyle(el).fontSize),
                    value:el.value
                })""")
                # Native textareas routinely expose a few extra scroll pixels
                # for font descenders and line-box rounding. Treat missing an
                # actual line as clipping, not 6-10 pixels of intrinsic slack.
                # Very large display faces can expose 20-35px of intrinsic
                # scroll slack without losing a line. Fail on a missing
                # meaningful fraction of a glyph, not native textarea rounding.
                slack = max(14, min(50, metrics["fontSize"] * .30))
                assert metrics["scroll"] - metrics["client"] <= slack, f"Clipped editing field {field} in {look} at {width}: {metrics}"
                assert metrics["client"] >= metrics["lineHeight"] * .85, f"Invalid text field height: {metrics}"
                assert metrics["align"] == "center", f"Editable text not centered: {field} {look} {width}"
            centers = page.evaluate("""() => {
              const mid = s => {const r=document.querySelector(s).getBoundingClientRect();
                return r.left + r.width/2;};
              return {hero:mid('.pf-hero-main'),name:mid('.pf-name'),
                      role:mid('.pf-role'),intro:mid('.pf-tagline'),
                      meta:mid('.pf-inline-meta')};
            }""")
            for item in ("name","role","intro","meta"):
                assert abs(centers[item]-centers["hero"]) <= 4, f"{item} off-centre in {look} at {width}: {centers}"
            assert page.evaluate("document.documentElement.scrollWidth") <= width + 2, f"Edit overflow in centred {look} at {width}"
            page.get_by_role("button", name="Customise your portfolio").click()
            if look in ("editorial","glass","brutal","playful"):
                page.screenshot(path=str(OUT / f"aligned-edit-{look}-{width}.png"))
            page.get_by_role("button", name="Preview portfolio").click()
            assert page.locator(".pf-name").evaluate("(el)=>getComputedStyle(el).textAlign") == "center", f"Preview title off-centre in {look}"
            assert page.locator(".pf-role").evaluate("(el)=>getComputedStyle(el).textAlign") == "center", f"Preview role off-centre in {look}"
            assert page.evaluate("document.documentElement.scrollWidth") <= width + 2, f"Preview overflow in {look} at {width}"
            # Actual painted geometry: the scroll affordance must sit within
            # its hero and share the hero's horizontal center, not overlap
            # the rounded edge or the following skills section.
            scroll = page.locator(".pf-hero .pf-scroll")
            if scroll.count() and scroll.is_visible():
                cue = scroll.evaluate("""el => {
                  const r=el.getBoundingClientRect(), h=el.closest('.pf-hero').getBoundingClientRect();
                  return {cx:r.left+r.width/2, heroCx:h.left+h.width/2,
                    top:r.top,bottom:r.bottom,heroTop:h.top,heroBottom:h.bottom};
                }""")
                assert abs(cue["cx"]-cue["heroCx"]) <= 5, f"Scroll cue off axis in {look} at {width}: {cue}"
                assert cue["top"] >= cue["heroTop"] - 2 and cue["bottom"] <= cue["heroBottom"] + 2, f"Scroll cue outside hero in {look} at {width}: {cue}"
                if look in ("editorial","glass","aero"):
                    scroll.screenshot(path=str(OUT / f"scroll-{look}-{width}.png"))
            if width <= 390:
                dock = page.locator(".dock.chrome").evaluate("""el => ({
                  background:getComputedStyle(el).backgroundColor,
                  blur:getComputedStyle(el).backdropFilter
                })""")
                assert dock["background"].startswith("rgba("), f"Mobile dock is opaque in {look}: {dock}"
                assert "blur(" in dock["blur"], f"Mobile dock lacks frosted depth in {look}: {dock}"

            if look in ("editorial","glass","brutal","playful"):
                page.screenshot(path=str(OUT / f"aligned-preview-{look}-{width}.png"))
            page.get_by_role("button", name="Edit portfolio").click()
            page.get_by_role("button", name="Customise your portfolio").click()

        page.get_by_role("button", name="Customise your portfolio").click()
        if width == 320:
            # A single very long name must not break the page on a phone.
            page.locator(".pf-name textarea").fill("AVeryLongUnbrokenProfessionalUsername")
            assert page.locator(".pf-name").get_attribute("data-name-fit") == "compact"
            page.get_by_role("button", name="Preview portfolio").click()
            assert page.evaluate("document.documentElement.scrollWidth") <= width + 2, "Unbroken name overflows viewport"
            page.screenshot(path=str(OUT / "aligned-long-name-320.png"))
        print(f"PASS alignment across 8 expressions in edit/preview at {width}")

        assert not errors, f"Uncaught browser errors at {width}: {errors}"
        context.close()
    browser.close()
print("PASS actual React route / browser smoke checks")
