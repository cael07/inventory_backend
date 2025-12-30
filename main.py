from fastapi import FastAPI, Depends, HTTPException
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
from database import Base, engine
from models import User, Product
from schemas import UserCreate, ProductCreate
from auth import hash_password, verify, create_token
from deps import get_db

app = FastAPI()

# Create DB tables
Base.metadata.create_all(bind=engine)

# Serve frontend/index.html
app.mount("/", StaticFiles(directory="../frontend", html=True), name="static")

# ---------------- AUTH ----------------

@app.post("/register")
def register(user: UserCreate, db: Session = Depends(get_db)):
    if db.query(User).filter_by(username=user.username).first():
        raise HTTPException(400, "User exists")

    u = User(username=user.username, password=hash_password(user.password))
    db.add(u)
    db.commit()
    return {"message": "registered"}

@app.post("/login")
def login(user: UserCreate, db: Session = Depends(get_db)):
    u = db.query(User).filter_by(username=user.username).first()
    if not u or not verify(user.password, u.password):
        raise HTTPException(401, "Invalid credentials")

    return {"access_token": create_token({"sub": u.username})}

# ---------------- PRODUCTS ----------------

@app.post("/product")
def save_product(product: ProductCreate, db: Session = Depends(get_db)):
    if db.query(Product).filter_by(barcode=product.barcode).first():
        raise HTTPException(400, "Product exists")

    p = Product(
        barcode=product.barcode,
        name=product.name,
        price=product.price
    )
    db.add(p)
    db.commit()
    return {"message": "saved"}

@app.get("/product/{barcode}")
def get_product(barcode: str, db: Session = Depends(get_db)):
    p = db.query(Product).filter_by(barcode=barcode).first()
    if not p:
        return {"found": False}

    return {
        "barcode": p.barcode,
        "name": p.name,
        "price": p.price
    }
