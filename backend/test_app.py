import pytest
from app import app, db
from models import User, Product, Order

@pytest.fixture
def client():
    # Cấu hình app cho môi trường test
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:' # Dùng DB tạm trên RAM để test
    
    with app.test_client() as client:
        with app.app_context():
            db.create_all()
            yield client
        # Cleanup sau khi test
        with app.app_context():
            db.drop_all()

def test_ts01_register_and_login(client):
    """
    TS01: Kịch bản Đăng ký và Đăng nhập hệ thống
    Mục tiêu: Đảm bảo luồng tạo tài khoản mới và xác thực người dùng hoạt động ổn định.
    Dữ liệu đầu vào: Tài khoản test, mật khẩu 1234.
    """
    # 1. Đăng ký tài khoản
    reg_response = client.post('/api/auth/register', json={
        'username': 'test_ts01_user',
        'password': '1234',
        'full_name': 'Người dùng Test'
    })
    assert reg_response.status_code == 201
    assert reg_response.get_json()['message'] == 'Đăng ký thành công'

    # 2. Đăng nhập với tài khoản vừa tạo
    login_response = client.post('/api/auth/login', json={
        'username': 'test_ts01_user',
        'password': '1234'
    })
    assert login_response.status_code == 200
    data = login_response.get_json()
    assert 'token' in data
    assert data['user']['name'] == 'Người dùng Test'

def test_ts02_pos_checkout_flow(client):
    """
    TS02: Kịch bản Quy trình bán hàng tại quầy (POS)
    Mục tiêu: Kiểm tra luồng thêm sản phẩm vào giỏ, tính toán tổng tiền và trừ số lượng tồn kho.
    """
    # Tạo user và lấy token để truy cập API
    client.post('/api/auth/register', json={'username': 'staff1', 'password': '123'})
    login_res = client.post('/api/auth/login', json={'username': 'staff1', 'password': '123'})
    token = login_res.get_json()['token']
    headers = {'Authorization': f'Bearer {token}'}

    # Seed dữ liệu sản phẩm (Aquafina)
    with app.app_context():
        p = Product(name='Nước tinh khiết Aquafina 500ml', barcode='8934588012112', price=5000, stock_quantity=100)
        db.session.add(p)
        db.session.commit()
        product_id = p.id

    # Thực hiện thanh toán (mua 2 chai)
    checkout_payload = {
        'items': [{'product_id': product_id, 'quantity': 2}],
        'payment_method': 'Cash',
        'discount': 0
    }
    
    res = client.post('/api/pos/checkout', json=checkout_payload, headers=headers)
    assert res.status_code == 200
    data = res.get_json()
    
    assert data['message'] == 'Thanh toán thành công'
    assert data['total'] == 10000  # 5000 * 2 = 10000

    # Kiểm tra tồn kho đã bị trừ chưa (100 - 2 = 98)
    with app.app_context():
        p_after = Product.query.get(product_id)
        assert p_after.stock_quantity == 98
        
        # Kiểm tra order có được tạo không
        order = Order.query.get(data['order_id'])
        assert order is not None
        assert order.total_amount == 10000

def test_ts03_login_failure(client):
    """
    TC_BB_02: Kịch bản Đăng nhập thất bại do sai mật khẩu
    """
    client.post('/api/auth/register', json={
        'username': 'test_fail',
        'password': '123'
    })
    
    # Sai mật khẩu
    login_fail_res = client.post('/api/auth/login', json={
        'username': 'test_fail',
        'password': 'wrong_password'
    })
    assert login_fail_res.status_code == 401
    assert login_fail_res.get_json()['error'] == 'Unauthorized'

def test_ts04_checkout_insufficient_stock(client):
    """
    TC_BB_05: Thanh toán thất bại do vượt quá tồn kho
    """
    client.post('/api/auth/register', json={'username': 'staff2', 'password': '123'})
    login_res = client.post('/api/auth/login', json={'username': 'staff2', 'password': '123'})
    token = login_res.get_json()['token']
    headers = {'Authorization': f'Bearer {token}'}

    with app.app_context():
        p = Product(name='Bánh Snack', barcode='893123456', price=10000, stock_quantity=5)
        db.session.add(p)
        db.session.commit()
        product_id = p.id

    checkout_payload = {
        'items': [{'product_id': product_id, 'quantity': 100}], # Yêu cầu 100, tồn kho 5
        'payment_method': 'Cash',
        'discount': 0
    }
    
    res = client.post('/api/pos/checkout', json=checkout_payload, headers=headers)
    assert res.status_code == 400
    assert 'không đủ tồn kho' in res.get_json()['error']

def test_ts05_checkout_discount_and_points(client):
    """
    TC_BB_06: Thanh toán kết hợp áp dụng giảm giá và thành viên
    """
    from models import Customer
    client.post('/api/auth/register', json={'username': 'staff3', 'password': '123'})
    login_res = client.post('/api/auth/login', json={'username': 'staff3', 'password': '123'})
    token = login_res.get_json()['token']
    headers = {'Authorization': f'Bearer {token}'}

    with app.app_context():
        # Thêm sản phẩm
        p = Product(name='Sữa tươi', barcode='893111', price=50000, stock_quantity=50)
        # Thêm khách hàng với 10 điểm tích lũy (tương đương 10,000đ)
        c = Customer(phone='0987654321', full_name='Khach VIP', points=10) 
        db.session.add_all([p, c])
        db.session.commit()
        product_id = p.id
        customer_id = c.id

    # Đơn hàng 100k (mua 2 hộp), dùng 10k discount
    checkout_payload = {
        'items': [{'product_id': product_id, 'quantity': 2}],
        'customer_id': customer_id,
        'payment_method': 'Cash',
        'discount': 10000
    }
    
    res = client.post('/api/pos/checkout', json=checkout_payload, headers=headers)
    assert res.status_code == 200
    data = res.get_json()
    assert data['total'] == 90000 # 100k - 10k
    
    with app.app_context():
        c_after = Customer.query.get(customer_id)
        # Thuật toán: Trừ 10 điểm đã dùng. Còn 0. 
        # Thanh toán xong 90k, cộng thêm 9 điểm.
        # Tổng điểm cuối = 9.
        assert c_after.points == 9

