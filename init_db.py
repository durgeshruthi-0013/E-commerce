# Database initializer 
from backend.database import SessionLocal, Product
from backend.auth import get_password_hash
from backend.database import User

db = SessionLocal()

# Check if products exist
products = db.query(Product).count()
if products == 0:
    # Add sample products
    sample_products = [
        Product(
            name="Laptop",
            description="High-performance laptop with 16GB RAM, 512GB SSD",
            price=999.99,
            stock=10,
            image_url="https://via.placeholder.com/150",
            category="Electronics"
        ),
        Product(
            name="Smartphone",
            description="Latest smartphone with amazing camera",
            price=699.99,
            stock=25,
            image_url="https://via.placeholder.com/150",
            category="Electronics"
        ),
        Product(
            name="Headphones",
            description="Noise-cancelling wireless headphones",
            price=199.99,
            stock=30,
            image_url="https://via.placeholder.com/150",
            category="Audio"
        ),
        Product(
            name="Keyboard",
            description="Mechanical keyboard with RGB lighting",
            price=89.99,
            stock=50,
            image_url="https://via.placeholder.com/150",
            category="Accessories"
        ),
    ]
    
    for product in sample_products:
        db.add(product)
    
    db.commit()
    print("✅ Sample products added!")
else:
    print(f"Products already exist: {products} products")

# Create admin user if not exists
admin = db.query(User).filter(User.username == "admin").first()
if not admin:
    admin_user = User(
        username="admin",
        email="admin@example.com",
        password_hash=get_password_hash("admin123"),
        role="admin"
    )
    db.add(admin_user)
    db.commit()
    print("✅ Admin user created! (username: admin, password: admin123)")
else:
    print("Admin user already exists")

db.close()
print("\n✅ Database initialization complete!")
