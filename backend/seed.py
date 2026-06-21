"""
Seed the database with demo data:
  - 1 admin, 2 vendors (with services), 1 end-user
  - 5 categories, several services

Run:  python seed.py
Login credentials are printed at the end.
"""
from app.database import Base, SessionLocal, engine
from app.models import Category, Role, Service, User, VendorProfile
from app.security import hash_password

Base.metadata.create_all(bind=engine)
db = SessionLocal()


def reset():
    for model in (Service, VendorProfile, Category, User):
        db.query(model).delete()
    db.commit()


def run():
    reset()

    cats = [("Home Cleaning", "home-cleaning"), ("Appliance Repair", "appliance-repair"),
            ("Beauty & Wellness", "beauty-wellness"), ("Electrical", "electrical"),
            ("Shifting & Moving", "shifting-moving")]
    cat_objs = {}
    for name, slug in cats:
        c = Category(name=name, slug=slug); db.add(c); cat_objs[slug] = c
    db.flush()

    admin = User(name="Platform Admin", email="admin@market.com",
                 hashed_password=hash_password("admin123"), role=Role.admin)
    user = User(name="Rahim Uddin", email="user@market.com",
                hashed_password=hash_password("user123"), role=Role.user)
    db.add_all([admin, user])

    # Vendor 1
    v1 = User(name="Sparkle Services", email="vendor1@market.com",
              hashed_password=hash_password("vendor123"), role=Role.vendor)
    db.add(v1); db.flush()
    vp1 = VendorProfile(user_id=v1.id, business_name="Sparkle Cleaning Co.",
                        description="Professional home & office cleaning.", phone="01700000001")
    db.add(vp1); db.flush()
    db.add_all([
        Service(vendor_id=vp1.id, category_id=cat_objs["home-cleaning"].id,
                title="Deep Home Cleaning (2 BHK)", price=2500,
                description="Full deep cleaning of a 2-bedroom flat."),
        Service(vendor_id=vp1.id, category_id=cat_objs["home-cleaning"].id,
                title="Sofa & Upholstery Cleaning", price=1200,
                description="Shampoo cleaning for sofas and chairs."),
        Service(vendor_id=vp1.id, category_id=cat_objs["beauty-wellness"].id,
                title="At-home Salon (Women)", price=1800,
                description="Facial, manicure and pedicure at home."),
    ])

    # Vendor 2
    v2 = User(name="FixIt Pros", email="vendor2@market.com",
              hashed_password=hash_password("vendor123"), role=Role.vendor)
    db.add(v2); db.flush()
    vp2 = VendorProfile(user_id=v2.id, business_name="FixIt Pros Ltd.",
                        description="Trusted appliance and electrical repair.", phone="01700000002")
    db.add(vp2); db.flush()
    db.add_all([
        Service(vendor_id=vp2.id, category_id=cat_objs["appliance-repair"].id,
                title="AC Servicing & Gas Refill", price=1500,
                description="Split/window AC servicing with gas top-up."),
        Service(vendor_id=vp2.id, category_id=cat_objs["electrical"].id,
                title="Home Wiring Inspection", price=900,
                description="Full electrical safety inspection."),
        Service(vendor_id=vp2.id, category_id=cat_objs["shifting-moving"].id,
                title="House Shifting (within city)", price=4000,
                description="Packers and movers for local relocation."),
    ])

    db.commit()
    print("Seeded successfully.\n")
    print("Login credentials:")
    print("  Admin   -> admin@market.com   / admin123")
    print("  Vendor1 -> vendor1@market.com / vendor123")
    print("  Vendor2 -> vendor2@market.com / vendor123")
    print("  User    -> user@market.com    / user123")
    print("\nTip: mock checkout succeeds with a card ending in an EVEN digit (e.g. 4242 4242 4242 4242),")
    print("     and fails with an odd last digit (e.g. ...4241).")


if __name__ == "__main__":
    run()
    db.close()
