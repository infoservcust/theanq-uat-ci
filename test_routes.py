from playwright.sync_api import sync_playwright
import os, json
os.makedirs('evidence', exist_ok=True)
routes=['funds','classes','series','investors','capital','expense','accrual','nav','allocation']
results={}
with sync_playwright() as p:
    b=p.chromium.launch()
    for name, vp in [('desktop',{'width':1280,'height':800}),('mobile',{'width':390,'height':844})]:
        pg=b.new_page(viewport=vp)
        for r in routes:
            pg.goto(f'https://theanq-backoffice-uat.antibbc.workers.dev/#{r}', wait_until='networkidle')
            pg.screenshot(path=f'evidence/{name}-{r}.png')
            results[f'{name}-{r}']=pg.title()
    b.close()
json.dump(results, open('evidence/results.json','w'), indent=2)
print(results)
