"""Intercept every browser request; no outside connections or actual OAuth."""
import pathlib
from playwright.sync_api import sync_playwright
HERE=pathlib.Path(__file__).resolve().parent
ROOT=HERE.parents[2]
ORIGIN='https://www.justmockai.com'
def main():
    with sync_playwright() as p:
        browser=p.chromium.launch(headless=True)
        for width in (390,1440):
            for case in ('disabled','failure','foreign-origin','guest','member','stale-member'):
                target='https://preview.invalid/account.html' if case=='foreign-origin' else ORIGIN+'/account.html'
                ctx=browser.new_context(viewport={'width':width,'height':820},service_workers='block')
                page=ctx.new_page(); requests=[]; errors=[]
                page.on('pageerror',lambda e: errors.append(str(e)))
                def route(r):
                    u=r.request.url
                    requests.append(u)
                    rp=u.split('?')[0].rsplit('/',1)[-1]
                    if u==target:
                        r.fulfill(status=200,content_type='text/html',body=(HERE/'account.html').read_text())
                    elif rp in ('account.js','account.css'):
                        r.fulfill(status=200,path=str(HERE/rp))
                    elif rp in ('studio.css','brand.css','favicon.svg'):
                        r.fulfill(status=200,path=str(ROOT/'website'/rp))
                    elif u==ORIGIN+'/api/account/status':
                        assert case!='foreign-origin'
                        if case=='failure':
                            r.fulfill(status=503,content_type='application/json',body='{}')
                        else:
                            member=case in ('member','stale-member')
                            import json
                            data={'available':case!='disabled','user':{'name':'Synthetic learner','email':'synthetic@example.invalid','canDelete':case=='member'} if member else None}
                            r.fulfill(status=200,content_type='application/json',body=json.dumps(data))
                    else:
                        r.abort()
                ctx.route('**/*',route)
                page.goto(target)
                page.wait_for_function("!document.getElementById('account-status').textContent.includes('Checking account')")
                assert page.locator('meta[name=robots]').get_attribute('content')=='noindex, nofollow'
                assert page.get_by_text('Sign in is optional.',exact=False).is_visible()
                assert page.locator('body').evaluate('(e) => e.scrollWidth <= window.innerWidth+1')
                if case in ('disabled','failure','foreign-origin'):
                    assert not page.get_by_role('button',name='Continue with Google').is_visible()
                    assert not page.get_by_role('button',name='Sign out').is_visible()
                    assert not page.get_by_text('synthetic@example.invalid').is_visible()
                elif case=='guest':
                    assert page.get_by_role('button',name='Continue with Google').is_visible()
                    assert not page.get_by_role('button',name='Sign out').is_visible()
                else:
                    assert page.get_by_text('synthetic@example.invalid').is_visible()
                    assert page.get_by_role('button',name='Sign out').is_visible()
                    page.get_by_text('Delete account',exact=True).click()
                    assert page.get_by_role('button',name='Delete my account').is_visible()==(case=='member')
                    assert page.get_by_role('button',name='Sign in again to delete account').is_visible()==(case=='stale-member')
                assert all(url.startswith((ORIGIN,'https://preview.invalid/')) for url in requests),requests
                assert not errors,errors
                ctx.close()
        browser.close()
    print('12 synthetic intercepted desktop/mobile account views passed; no provider/real user/network access.')
if __name__=='__main__':
    main()
