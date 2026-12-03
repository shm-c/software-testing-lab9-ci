import sys
from pathlib import Path
import pytest
from playwright.sync_api import sync_playwright, expect
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from ui_browser import launch
BASE='http://127.0.0.1:8010'
@pytest.fixture
def page():
    with sync_playwright() as p:
        b=launch(p); pg=b.new_page(); pg.goto(BASE,wait_until='load')
        yield pg
        b.close()
def login(page,u,p):
    page.fill('#username',u); page.fill('#password',p); page.click('#login-btn')
def test_success(page):
    login(page,'tester','secret123')
    expect(page.locator('#login-msg')).to_have_attribute('data-state','ok')
def test_short_username(page):
    login(page,'ab','secret123')
    expect(page.locator('#login-msg')).to_have_attribute('data-state','error')
def test_short_password(page):
    login(page,'tester','12345')
    expect(page.locator('#login-msg')).to_have_attribute('data-state','error')
def test_exact_boundaries(page):
    login(page,'abc','123456')
    expect(page.locator('#login-msg')).to_have_attribute('data-state','ok')
def test_trim_empty(page):
    login(page,'   ','123456')
    expect(page.locator('#login-msg')).to_have_attribute('data-state','error')
def test_slow_refresh(page):
    page.goto(BASE+'/?slow=1')
    expect(page.locator('.device-item')).to_have_count(2)
    page.click('#refresh-btn')
    expect(page.locator('.device-item')).to_have_count(2)
    expect(page.locator('[data-device-id="1"]')).to_have_count(1)
    expect(page.locator('[data-device-id="2"]')).to_have_count(1)
