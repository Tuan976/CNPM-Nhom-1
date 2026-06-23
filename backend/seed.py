from app import app
from models import db, User, Product, Category
from werkzeug.security import generate_password_hash

with app.app_context():
    # 1. Reset toàn bộ database (xóa cũ tạo mới)
    db.drop_all()
    db.create_all()
    print("Đã reset và tạo bảng mới thành công!")

    # 2. Thêm Admin
    admin = User.query.filter_by(username='admin').first()
    if not admin:
        admin = User(
            username='admin',
            password=generate_password_hash('123456'),
            full_name='Quản trị viên',
            role='admin'
        )
        db.session.add(admin)
        print("Tạo tài khoản Admin (admin / 123456) thành công!")

    # 3. Thêm danh mục mẫu phong phú hơn
    categories = ['Thực phẩm', 'Đồ uống', 'Gia vị', 'Đồ gia dụng', 'Chăm sóc cá nhân']
    cat_objs = {}
    for c_name in categories:
        cat = Category.query.filter_by(name=c_name).first()
        if not cat:
            cat = Category(name=c_name)
            db.session.add(cat)
        cat_objs[c_name] = cat
        
    db.session.commit()

    # Cập nhật lại biến tham chiếu danh mục
    cat_food = cat_objs['Thực phẩm']
    cat_drink = cat_objs['Đồ uống']
    cat_spice = cat_objs['Gia vị']
    cat_home = cat_objs['Đồ gia dụng']
    cat_care = cat_objs['Chăm sóc cá nhân']

    # 4. Thêm danh sách sản phẩm siêu thị mẫu
    if Product.query.count() == 0:
        raw_products = [
            # Thực phẩm
            ('Mì Hảo Hảo Tôm Chua Cay', 4500, 3500, 150, 'Gói', cat_food.id),
            ('Mì Omachi Xốt Vang', 8000, 6500, 120, 'Gói', cat_food.id),
            ('Phở bò Vifon', 7000, 5500, 100, 'Gói', cat_food.id),
            ('Bánh quy Cosy Marie 168g', 22000, 18000, 50, 'Gói', cat_food.id),
            ('Bánh AFC lúa mì', 25000, 20000, 60, 'Hộp', cat_food.id),
            ('Kẹo dẻo Chupa Chups', 15000, 11000, 80, 'Gói', cat_food.id),
            ('Xúc xích Vissan 200g', 28000, 22000, 60, 'Gói', cat_food.id),
            ('Thịt hộp Hạ Long', 35000, 28000, 40, 'Hộp', cat_food.id),
            ('Sữa chua Vinamilk có đường', 26000, 22000, 150, 'Lốc', cat_food.id),
            ('Sữa chua TH True Milk', 28000, 23000, 100, 'Lốc', cat_food.id),
            ('Gạo ST25 5kg', 180000, 150000, 30, 'Bao', cat_food.id),
            ('Cá mòi hộp 3 Cô Gái', 18000, 14000, 50, 'Hộp', cat_food.id),
            ('Snack Oishi Cay', 6000, 4500, 200, 'Gói', cat_food.id),
            ("Snack khoai tây Lay's", 12000, 9000, 100, 'Gói', cat_food.id),
            ('Sữa đặc Ông Thọ', 22000, 18000, 80, 'Lon', cat_food.id),
            # Đồ uống
            ('Nước ngọt Coca Cola 330ml', 10000, 8000, 120, 'Lon', cat_drink.id),
            ('Nước ngọt Pepsi 330ml', 10000, 8000, 120, 'Lon', cat_drink.id),
            ('Nước ngọt 7Up 330ml', 10000, 8000, 100, 'Lon', cat_drink.id),
            ('Trà ô long Tea+ Plus 455ml', 11000, 8500, 100, 'Chai', cat_drink.id),
            ('Trà xanh Không Độ', 10000, 7500, 100, 'Chai', cat_drink.id),
            ('Nước khoáng Lavie 500ml', 5000, 3500, 300, 'Chai', cat_drink.id),
            ('Nước tinh khiết Aquafina 500ml', 5000, 3500, 300, 'Chai', cat_drink.id),
            ('Bia Heineken 330ml', 19000, 16500, 240, 'Lon', cat_drink.id),
            ('Bia Tiger 330ml', 16000, 14000, 240, 'Lon', cat_drink.id),
            ('Bia 333 330ml', 12000, 10000, 240, 'Lon', cat_drink.id),
            ('Sữa tươi Vinamilk 180ml', 8000, 6500, 200, 'Hộp', cat_drink.id),
            ('Sữa đậu nành Fami', 5000, 4000, 150, 'Hộp', cat_drink.id),
            ('Nước ép trái cây Vfresh', 45000, 38000, 40, 'Hộp', cat_drink.id),
            ('Cafe lon Birdy', 12000, 9500, 60, 'Lon', cat_drink.id),
            ('Nước tăng lực Redbull', 12000, 9500, 150, 'Lon', cat_drink.id),
            # Gia vị
            ('Nước mắm Nam Ngư 500ml', 25000, 20000, 40, 'Chai', cat_spice.id),
            ('Nước mắm Chinsu', 35000, 28000, 30, 'Chai', cat_spice.id),
            ('Nước tương Maggi 300ml', 15000, 12000, 50, 'Chai', cat_spice.id),
            ('Dầu ăn Tường An 1 Lít', 52000, 45000, 60, 'Chai', cat_spice.id),
            ('Dầu ăn Neptune 1 Lít', 55000, 48000, 50, 'Chai', cat_spice.id),
            ('Đường tinh luyện Biên Hòa 1kg', 25000, 21000, 80, 'Gói', cat_spice.id),
            ('Muối I-ốt 500g', 6000, 4500, 100, 'Gói', cat_spice.id),
            ('Bột ngọt Ajinomoto 454g', 32000, 27000, 60, 'Gói', cat_spice.id),
            ('Hạt nêm Knorr 400g', 38000, 32000, 50, 'Gói', cat_spice.id),
            ('Tương ớt Chinsu 250g', 12000, 9500, 80, 'Chai', cat_spice.id),
            # Đồ gia dụng
            ('Nước rửa chén Sunlight 750g', 31000, 26000, 80, 'Chai', cat_home.id),
            ('Nước lau sàn Vim 1L', 35000, 29000, 60, 'Chai', cat_home.id),
            ('Bột giặt OMO 800g', 45000, 38000, 90, 'Gói', cat_home.id),
            ('Nước xả vải Downy 800ml', 65000, 55000, 40, 'Túi', cat_home.id),
            ('Giấy vệ sinh Bless You 10 cuộn', 65000, 55000, 100, 'Lốc', cat_home.id),
            # Chăm sóc cá nhân
            ('Dầu gội Clear Men 630g', 155000, 135000, 30, 'Chai', cat_care.id),
            ('Dầu gội Sunsilk 650g', 135000, 115000, 40, 'Chai', cat_care.id),
            ('Sữa tắm Lifebuoy 800g', 145000, 125000, 40, 'Chai', cat_care.id),
            ('Kem đánh răng P/S 190g', 38000, 30000, 70, 'Hộp', cat_care.id),
            ('Kem đánh răng Colgate 200g', 40000, 32000, 60, 'Hộp', cat_care.id)
        ]
        
        products = []
        for i, (name, price, cost, stock, unit, cat_id) in enumerate(raw_products):
            # Tạo barcode duy nhất cho 50 sản phẩm
            barcode = f"893{str(1000000000 + i)}"
            products.append(Product(barcode=barcode, name=name, price=price, cost_price=cost, stock_quantity=stock, unit=unit, category_id=cat_id))
        
        db.session.add_all(products)
        db.session.commit()
        print(f"Tạo {len(products)} sản phẩm siêu thị mẫu thành công!")
    else:
        print("Sản phẩm đã có sẵn, bỏ qua.")
        
    print("✅ HOÀN TẤT SEED DATA! Bạn có thể đăng nhập bằng tài khoản admin / 123456")
