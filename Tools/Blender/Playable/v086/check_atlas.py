"""Exercise the actual embedded HTML offline, including canvas clicks and image comparison."""
import argparse
from pathlib import Path
from playwright.sync_api import sync_playwright


def check(file: Path, shot: Path | None):
    errors=[]
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path='/usr/bin/chromium')
        page=browser.new_page(viewport={'width':1360,'height':920},offline=True)
        page.on('pageerror',lambda e:errors.append(str(e)))
        body=file.read_bytes()
        page.route('http://localhost:3088/',lambda route:route.fulfill(content_type='text/html',body=body))
        page.goto('http://localhost:3088/')
        page.wait_for_function('document.querySelector("#before").naturalWidth===960 && document.querySelector("#after").naturalWidth===960')
        assert page.locator('#shot option').count()>=30
        assert page.locator('#legend input').count()==page.evaluate('Object.keys(data.model.layers).length')
        assert page.evaluate('data.audit.sectors.length')==441
        assert page.evaluate('photo.naturalWidth')==2000
        page.locator('button[data-region="Nádraží"]').click()
        assert page.locator('#features li').count()>=8
        page.locator('#features button').first.click()
        assert 'předprostor' in page.locator('#detail-title').text_content()
        page.select_option('#certainty','odhad')
        assert not page.locator('#features li').count()
        page.select_option('#certainty','')
        page.locator('button[data-region="Škola"]').click()
        assert page.locator('#features li').count()>=4
        page.locator('#open-on').check()
        assert page.locator('#features li').count()==page.evaluate('data.audit.runtime_findings.length')
        page.locator('#features button').first.click()
        assert page.get_by_text('Závažnost',exact=True).is_visible()
        page.locator('#open-on').uncheck()
        page.locator('#world').click()
        page.locator('#grid-on').check()
        page.locator('#repairs-on').uncheck()
        h=page.locator('#map').bounding_box()
        page.locator('#map').click(position={'x':h['width']*.45,'y':h['height']*.43})
        assert page.locator('#detail-title').text_content().startswith('Sektor')
        page.locator('#camera-on').check()
        page.locator('#next').click()
        page.locator('#split').fill('65')
        assert page.locator('#compare').evaluate("e=>e.style.getPropertyValue('--cut')")=='65%'
        page.wait_for_function('document.querySelector("#after").naturalWidth===960')
        if shot:
            page.locator('button[data-region="Nádraží"]').click()
            page.locator('#repairs-on').check()
            page.locator('#grid-on').uncheck()
            page.locator('#camera-on').uncheck()
            page.select_option('#shot','11')
            page.wait_for_function('document.querySelector("#after").naturalWidth===960')
            page.screenshot(path=str(shot),full_page=True)
        page.set_viewport_size({'width':410,'height':760})
        page.wait_for_function('document.documentElement.scrollWidth <= innerWidth+1')
        assert not errors,errors
        print('PASS 441 sectors, material toggles, ortho, confidence, findings, comparison split, desktop/mobile, offline')
        browser.close()


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('atlas',type=Path)
    p.add_argument('--shot',type=Path)
    a=p.parse_args()
    check(a.atlas,a.shot)
