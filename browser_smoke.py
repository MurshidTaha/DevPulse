import json, os, subprocess, threading
from functools import partial
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parent
class Handler(SimpleHTTPRequestHandler):
    def log_message(self,*args):pass
server=ThreadingHTTPServer(('127.0.0.1',0),partial(Handler,directory=str(root/'site')));threading.Thread(target=server.serve_forever,daemon=True).start()
try:
  with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=r'C:\Program Files\Google\Chrome\Application\chrome.exe',headless=True);page=browser.new_page(viewport={'width':1440,'height':900});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto(f'http://127.0.0.1:{server.server_port}/')
    if os.environ.get('DEVPULSE_LIVE_TEST')=='1':
      token=subprocess.check_output(['gh','auth','token'],text=True).strip();page.get_by_label('Optional access token').fill(token);del token
      page.get_by_role('button',name='Connect',exact=True).click();page.wait_for_function("!document.getElementById('connect').disabled",timeout=60000);print('Live account connection:',page.locator('#github-status').inner_text());page.get_by_text('@MurshidTaha',exact=False).wait_for(timeout=10000);page.wait_for_function("document.querySelector('#repo-select').options.length > 0",timeout=30000);page.locator('#repo-select').select_option('MurshidTaha/DevPulse');page.wait_for_function("document.querySelector('#github-status').textContent.startsWith('Last refreshed')",timeout=30000);assert page.locator('#token').input_value()=='';page.screenshot(path=str(root/'docs'/'github-workspace.png'),full_page=True);page.get_by_role('button',name='Disconnect').click();assert not page.locator('#github-dashboard').is_visible();print('Actual authenticated GitHub API browser connection passed.')
    calls=[]
    def mock(route):
      path=route.request.url.split('api.github.com',1)[1];calls.append((path,route.request.headers.get('authorization')))
      if path=='/user':data={'login':'otherdev','name':'Other Developer'}
      elif path.startswith('/user/repos'):data=[{'full_name':'otherdev/private-repo','private':True,'archived':False}]
      elif path=='/users/octocat':data={'login':'octocat','name':'Public Developer'}
      elif path.startswith('/users/octocat/repos'):data=[{'full_name':'octocat/public-repo','private':False,'archived':False}]
      elif '/actions/runs' in path:data={'workflow_runs':[{'name':'CI','conclusion':'success','status':'completed','head_branch':'main','updated_at':'2026-01-01','html_url':'https://github.com/otherdev/private-repo/actions'}]}
      elif '/commits' in path or '/pulls' in path:data=[]
      else:data={'full_name':'otherdev/private-repo','open_issues_count':2}
      route.fulfill(json=data,headers={'Access-Control-Allow-Origin':'*','Access-Control-Allow-Headers':'authorization,accept','Access-Control-Allow-Methods':'GET, OPTIONS'})
    page.route('https://api.github.com/**',mock);page.get_by_label('GitHub username').fill('octocat');page.get_by_role('button',name='Connect',exact=True).click();page.get_by_text('@octocat',exact=False).wait_for();page.wait_for_function("document.querySelector('#github-status').textContent.startsWith('Last refreshed')");assert page.locator('#repo-select').input_value()=='octocat/public-repo';assert all(token is None for _,token in calls);page.get_by_role('button',name='Disconnect').click();calls.clear();page.get_by_label('Optional access token').fill('synthetic-read-only-token');page.get_by_role('button',name='Connect',exact=True).click();page.get_by_text('@otherdev',exact=False).wait_for();page.wait_for_function("document.querySelector('#github-status').textContent.startsWith('Last refreshed')");assert page.locator('#token').input_value()=='';assert page.locator('#repo-select').input_value()=='otherdev/private-repo';assert all(token=='Bearer synthetic-read-only-token' for _,token in calls);assert page.evaluate("JSON.stringify(localStorage).includes('synthetic-read-only-token')") is False;page.get_by_role('button',name='Disconnect').click();page.set_viewport_size({'width':390,'height':844});assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+1');assert not errors,errors;print('DevPulse passed: separate public/private accounts, scoped API requests, ephemeral token, disconnect and responsive layout.');browser.close()
finally:server.shutdown();server.server_close()
