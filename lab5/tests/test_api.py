"""Assertions use facts.md only; fixtures are discovered through documented API."""
from decimal import Decimal, ROUND_HALF_UP
import pytest
import requests
BASE='http://127.0.0.1:5050'
def get(path,**kwargs): return requests.get(BASE+path,timeout=5,**kwargs)
def post(body): return requests.post(BASE+'/api/orders',json=body,timeout=5)
# 依据facts.md：F27第33行；OpenAPI #/paths/~1api~1_reset/post/responses/200
@pytest.fixture(autouse=True)
def reset():
    r=requests.post(BASE+'/api/_reset',timeout=5)
    assert r.status_code==200 and r.json()['ok'] is True
@pytest.fixture
def products():
    r=get('/api/products'); assert r.status_code==200
    b=r.json();check_listing(b)
    if 'items' not in b or not b['items']: pytest.skip('环境未提供商品样本，无法构造数据相关场景')
    return b['items']
def error(r,status,code):
    assert r.status_code==status
    assert r.json()['code']==code
    assert isinstance(r.json()['message'],str)
def check_product(p):
    assert isinstance(p['id'],int) and not isinstance(p['id'],bool)
    assert isinstance(p['name'],str)
    assert type(p['price']) in (int,float)
    assert type(p['stock']) is int
    assert p['status'] in ('on','off')
def check_listing(b):
    assert isinstance(b,dict)
    if 'total' in b: assert type(b['total']) is int
    if 'items' in b:
        assert isinstance(b['items'],list)
        for p in b['items']: check_product(p)

def check_order(o):
    for field in ('order_id','product_id','quantity'):
        assert type(o[field]) is int
    assert type(o['amount']) in (int,float)
    assert type(o['state']) is str and o['state']=='created'
# 依据facts.md：F01第7行、F02第8行、F03第9行、F04第10行、F05第11行、F14第20行；OpenAPI #/paths/~1api~1products/get/responses/200
def test_list():
    r=get('/api/products'); assert r.status_code==200
    check_listing(r.json())
# 依据facts.md：F01第7行、F05第11行、F13第19行、F14第20行；OpenAPI #/paths/~1api~1products/get/responses/200
@pytest.mark.parametrize('status',['on','off'])
def test_filter(status,products):
    r=get('/api/products',params={'status':status}); assert r.status_code==200
    expected_ids={p['id'] for p in products if p['status']==status}
    b=r.json();check_listing(b)
    if 'items' not in b: pytest.skip('响应未提供可选items，无法判定过滤内容')
    items=b['items']
    assert {p['id'] for p in items}==expected_ids
    assert all(p['status']==status for p in items)
# 依据facts.md：F11第17行、F12第18行、F13第19行、F15第21行；OpenAPI #/paths/~1api~1products/get/responses/400
def test_bad_status(): error(get('/api/products',params={'status':'unknown'}),400,'E_PARAM')
# 依据facts.md：F01第7行、F02第8行、F03第9行、F04第10行、F05第11行、F16第22行、F17第23行；OpenAPI #/paths/~1api~1products~1{pid}/get/responses/200
def test_detail(products):
    p=products[0]; r=get('/api/products/'+str(p['id']))
    assert r.status_code==200; check_product(r.json())
    assert all(r.json()[key]==p[key] for key in ('id','name','price','stock','status'))
# 依据facts.md：F11第17行、F12第18行、F16第22行、F18第24行；OpenAPI #/paths/~1api~1products~1{pid}/get/responses/404
def test_missing_product(products):
    absent=max(p['id'] for p in products)+1000
    error(get('/api/products/'+str(absent)),404,'E_NOT_FOUND')
# 依据facts.md：F11第17行、F12第18行、F19第25行、F21第27行；OpenAPI #/paths/~1api~1orders/post/requestBody
@pytest.mark.parametrize('qty',[0,100,1.5,True,'1'])
def test_bad_qty(products,qty): error(post({'product_id':products[0]['id'],'quantity':qty}),400,'E_PARAM')
# 依据facts.md：F11第17行、F12第18行、F19第25行、F21第27行；OpenAPI #/paths/~1api~1orders/post/requestBody
@pytest.mark.parametrize('body',[{}, {'product_id':1},{'quantity':1},{'product_id':'1','quantity':1}])
def test_missing_or_invalid_fields(body): error(post(body),400,'E_PARAM')
# 依据facts.md：F06第12行、F07第13行、F08第14行、F09第15行、F10第16行、F19第25行、F20第26行、F24第30行、F25第31行；OpenAPI #/paths/~1api~1orders~1{oid}/get/responses/200
def test_order_roundtrip(products):
    p=next(p for p in products if p['status']=='on' and p['stock']>0 and p['price']>=1)
    r=post({'product_id':p['id'],'quantity':1}); assert r.status_code==200
    o=r.json(); check_order(o)
    assert o['product_id']==p['id'] and o['quantity']==1 and o['state']=='created'
    assert o['amount']==float(Decimal(str(p['price'])).quantize(Decimal('.01'),rounding=ROUND_HALF_UP))
    r=get('/api/orders/'+str(o['order_id'])); assert r.status_code==200; check_order(r.json())
    assert all(r.json()[key]==o[key] for key in ('order_id','product_id','quantity','amount','state'))
# 依据facts.md：F03第9行、F09第15行、F19第25行、F20第26行；OpenAPI #/components/schemas/Order/properties/amount
def test_half_up(products):
    candidates=[p for p in products if p['status']=='on' and p['stock']>0 and Decimal(str(p['price']))%Decimal('.01')==Decimal('.005')]
    assert candidates, '环境数据缺少半分舍入样本，不能验证该规则'
    p=candidates[0]; r=post({'product_id':p['id'],'quantity':1}); assert r.status_code==200
    expected=float(Decimal(str(p['price'])).quantize(Decimal('.01'),rounding=ROUND_HALF_UP))
    assert r.json()['amount']==expected
# 依据facts.md：F08第14行、F10第16行、F19第25行、F20第26行；OpenAPI #/paths/~1api~1orders/post/requestBody
def test_upper_quantity(products):
    p=next(p for p in products if p['status']=='on' and p['stock']>=99)
    r=post({'product_id':p['id'],'quantity':99}); assert r.status_code==200
    assert r.json()['quantity']==99 and r.json()['state']=='created'
# 依据facts.md：F11第17行、F12第18行、F19第25行、F23第29行；OpenAPI #/paths/~1api~1orders/post/responses/409
def test_off_shelf(products):
    p=next(p for p in products if p['status']=='off')
    error(post({'product_id':p['id'],'quantity':1}),409,'E_OFF_SHELF')
# 依据facts.md：F11第17行、F12第18行、F19第25行、F23第29行；OpenAPI #/paths/~1api~1orders/post/responses/409
def test_no_stock(products):
    p=next(p for p in products if p['status']=='on' and p['stock']==0)
    error(post({'product_id':p['id'],'quantity':1}),409,'E_NO_STOCK')
# 依据facts.md：F11第17行、F12第18行、F19第25行、F22第28行；OpenAPI #/paths/~1api~1orders/post/responses/404
def test_order_missing_product(products):
    error(post({'product_id':max(p['id'] for p in products)+1000,'quantity':1}),404,'E_NOT_FOUND')
# 依据facts.md：F11第17行、F12第18行、F24第30行、F26第32行；OpenAPI #/paths/~1api~1orders~1{oid}/get/responses/404
def test_missing_order(): error(get('/api/orders/999999'),404,'E_NOT_FOUND')
