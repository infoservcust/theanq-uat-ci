from playwright.sync_api import sync_playwright
import os, json, sys
import xml.etree.ElementTree as ET
from datetime import datetime, timezone

os.makedirs('evidence', exist_ok=True)
routes = ['funds', 'classes', 'series', 'investors', 'capital', 'expense', 'accrual', 'nav', 'allocation']
base_url = 'https://theanq-backoffice-uat.antibbc.workers.dev'
results = []

with sync_playwright() as p:
    b = p.chromium.launch()
    for name, vp in [('desktop', {'width': 1280, 'height': 800}), ('mobile', {'width': 390, 'height': 844})]:
        pg = b.new_page(viewport=vp)
        for r in routes:
            url = f'{base_url}/#{r}'
            status = 'pass'
            error = None
            title = ''
            try:
                pg.goto(url, wait_until='networkidle')
                title = pg.title()
                assert 'Theanq' in pg.content(), f"Page does not contain 'Theanq': {url}"
            except Exception as exc:
                status = 'fail'
                error = str(exc)
            try:
                pg.screenshot(path=f'evidence/{name}-{r}.png')
            except Exception:
                pass
            results.append({
                'route': r,
                'viewport': name,
                'url': url,
                'title': title,
                'assertion': "page contains 'Theanq'",
                'status': status,
                'error': error,
            })
        pg.close()
    b.close()

passed = sum(1 for item in results if item['status'] == 'pass')
failed = len(results) - passed
summary = {
    'generated_at': datetime.now(timezone.utc).isoformat(),
    'base_url': base_url,
    'total': len(results),
    'passed': passed,
    'failed': failed,
    'results': results,
}
with open('evidence/results.json', 'w', encoding='utf-8') as f:
    json.dump(summary, f, indent=2)

suite = ET.Element('testsuite', {
    'name': 'theanq-routes',
    'tests': str(len(results)),
    'failures': str(failed),
    'errors': '0',
})
for item in results:
    case = ET.SubElement(suite, 'testcase', {
        'classname': item['viewport'],
        'name': f"{item['route']} page contains Theanq",
    })
    if item['status'] == 'fail':
        failure = ET.SubElement(case, 'failure', {'message': item['error'] or 'Assertion failed'})
        failure.text = item['error'] or 'Assertion failed'
ET.ElementTree(suite).write('evidence/junit.xml', encoding='utf-8', xml_declaration=True)

print(json.dumps(summary, indent=2))
if failed:
    sys.exit(1)
