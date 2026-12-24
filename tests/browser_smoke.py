from playwright.sync_api import sync_playwright
import os
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.getenv("BROWSER_PATH"))
 p=b.new_page()
 errors=[]
 p.on('pageerror',lambda e:errors.append(str(e)))
 p.goto('http://127.0.0.1:8787/',wait_until='networkidle')
 p.fill('#title','Test desk')
 p.fill('#baseline','0.67')
 p.click('#best')
 p.check('#cur')
 state=p.evaluate('settings()')
 p.click('#save')
 p.wait_for_function("document.querySelector('#saved').options.length>0")
 p.reload(wait_until='networkidle')
 p.click('#load')
 assert state==p.evaluate("settings()")
 assert p.input_value('#baseline')=='0.67'
 assert p.locator('#examples button').count()==6
 p.on('dialog',lambda d:d.accept())
 p.click('#remove')
 p.wait_for_function("document.querySelector('#saved').options.length===0")
 assert not errors,errors
 print('Browser passed')
