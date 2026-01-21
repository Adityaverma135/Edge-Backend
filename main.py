from fastapi import FastAPI, Depends, HTTPException, Request, Form, UploadFile, File, Response
from fastapi.responses import FileResponse
from database import session, engine
import profile_model
import cart_model
import cr_acc_model
from account_model import CreateUser
from sqlalchemy.orm import Session
from hash import hash_password , verify_password
from login_model import LoginRequest
from token_utils import generate_raw_refresh_token, hash_refresh_token, utc_now, verify_refresh_token
from jwt_utils import encode_token, decode_token, decode_verification_token, encode_token_verify
from datetime import timedelta
import refresh_token_model 
import os
import product_model as product_model
from product import ProductCreate
from otp_model import Otp
import secrets
import string
import smtplib
from email.message import EmailMessage
from fastapi.security import OAuth2PasswordBearer
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi import Security
from reset import Reset_password
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from cart import CartAddRequest
from jwt import ExpiredSignatureError, InvalidTokenError
from typing import List, Optional
import random
from datetime import datetime
import order_model 
from billing import Billing

import cloudinary
import cloudinary.uploader 
from cloudinary.utils import cloudinary_url

# Configuration       
cloudinary.config( 
    cloud_name = "dai350fiu", 
    api_key = "435898848697766", 
    api_secret = "UKVpKvTaG_rbOTl8IKAJfGKQrEA", # Click 'View API Keys' above to copy your API secret
    secure=True
)



bearer_scheme = HTTPBearer()

REFRESH_TOKEN_EXPIRE_DAYS = int(os.getenv("REFRESH_TOKEN_EXPIRE_DAYS", 30))

cr_acc_model.Base.metadata.create_all(bind=engine)


oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

def get_current_user_id(tokens: str = Depends(oauth2_scheme)):
    try:
        payload = decode_token(tokens)
        user_id = payload.get("user_id")

        if user_id is None:
            raise HTTPException(status_code=401, detail="Invalid or missing user id")
        
        return user_id

    except:
        raise HTTPException(status_code=401, detail="Invalid or expired token")

def get_current_user_id_verify(request :Request):
    token = request.cookies.get("access_token")
    print(token)
    

   
app = FastAPI()
app.mount("/static", StaticFiles(directory="C:\\Users\\lenovo\\Desktop\\backend\\frontend"), name="static")


def get_db():
    db = session()
    try:
        yield db
    finally:
        db.close()
  


@app.get("/")
def root():
    return RedirectResponse(url="/static/home.html",status_code=302)


@app.get("/signup")
def signup_page():
    return RedirectResponse("/static/signup.html")

@app.post("/signup")
def create_account(name: str = Form(...),
    email: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db)):
    hashed_pwd = hash_password(password)
    password = hashed_pwd
    digits = string.digits
    otp = ''
    for x in range(6):
        otp = otp + secrets.choice(digits)
    
    sever = smtplib.SMTP('smtp.gmail.com', 587)
    sever.starttls()
    sever.login('aditver135@gmail.com','nuev nssg tofb xlcr')
    from_mail = 'aditver135@gmail.com'
    to_mail = email

    msg = EmailMessage()
    msg['Subject'] = "OTP Verification"
    msg['From'] = from_mail
    msg['To'] = to_mail
    msg.set_content("Your OTP is: " + otp)
    sever.send_message(msg)
    sever.quit()

    new_acc = cr_acc_model.CreateAccount(
        name = name,
        email = email,
        password = password,
        otp = otp
    )
    db.add(new_acc)
    db.commit()
    db.refresh(new_acc)

    user = db.query(cr_acc_model.CreateAccount).filter(cr_acc_model.CreateAccount.email == email).first()

    new_profile = profile_model.Profile(
        customer_id = user.id,
        name = name,
        email = email
    )

    db.add(new_profile)
    db.commit()
    db.refresh(new_profile)

    access_payload = {"user_id": new_acc.id, "email": new_acc.email, "purpose": "email_verify"}
    access_token = encode_token_verify(access_payload)

    response = RedirectResponse(url="/static/verify.html", status_code=302)

    response.set_cookie(
        key="access_token",
        value=access_token,
        secure=False,
        samesite="lax",
        max_age=3600,
        httponly=True
    )
    
    return response



@app.get("/login")
def login():
    return RedirectResponse(url="/static/login.html", status_code=302)

@app.post("/login")
def login(request: Request, email:str = Form(...),password:str = Form(...), db: Session = Depends(get_db)):
    user = db.query(cr_acc_model.CreateAccount).filter(cr_acc_model.CreateAccount.email == email).first()
    if user is None or not verify_password(password, user.password):
        raise HTTPException(status_code=400, detail="Invalid credentials")

    if not user.is_verified:
        raise HTTPException(status_code=403, detail="Email not verified")

    access_payload = {"user_id": user.id, "email": user.email, "role": user.role}
    access_token = encode_token(access_payload)

    raw_refresh = generate_raw_refresh_token()
    hashed_refresh = hash_refresh_token(raw_refresh)
    expires_at = utc_now() + timedelta(days=30)

    user_agent = request.headers.get("user-agent")
    ip = request.client.host if request.client else None

    refresh_row = refresh_token_model.RefreshToken(
        user_id=user.id,
        token_hash=raw_refresh,
        user_agent=user_agent,
        ip_address=ip,
        is_revoked=False,
        expires_at=expires_at
    )
    db.add(refresh_row)
    db.commit()
    db.refresh(refresh_row)
    
    response = RedirectResponse(url='/static/home.html', status_code=302)

    response.set_cookie(
        key="access_token",
        value=access_token,
        secure=False,
        samesite="lax",
        max_age=3600,
        httponly=True
    )

    response.set_cookie(
    key="refresh_token",
    value=raw_refresh,
    httponly=True,
    secure=False,              
    samesite="strict",        
    max_age=30 * 24 * 60 * 60 
    )

    return response

@app.get('/search')
def search():
    return FileResponse("frontend/search.html")

@app.get("/search_q={query}")
def get_product(query: str, db: Session = Depends(get_db)):
    query = query.lower()
    product = db.query(product_model.Products).filter(product_model.Products.category==query).all()
    response = []

    for p in product:
        response.append({
            "id": p.id,
            "product_id": p.product_id,
            "name": p.name,
            "category": p.category,
            "description": p.description,
            "price": p.price,
            "quantity": p.quantity,
            "image": p.img_url[0] if p.img_url else None
        })

    print(response)
        
    return response

@app.get('/add_products')
def add_product():
    return RedirectResponse(url="/static/add_product.html", status_code=302)

@app.post("/admin/add_product")
def add_product(
        p_id: str = Form(...),
        p_name: str = Form(...),
        category: str = Form(...),
        descp: str = Form(...),
        price: int = Form(...),
        quantity: int = Form(...),
        files: List[UploadFile] = File(...),
        db: Session = Depends(get_db)
    ):

    image_urls = []

    for file in files:
        upload = cloudinary.uploader.upload(file.file)
        image_urls.append(upload["secure_url"])


    data = {
        "p_id": p_id.lower(),
        "p_name": p_name.lower(),
        "category": category.lower(),
        "descp": descp.lower(),
        "price": price,
        "quantity": quantity,
        "url": image_urls
    }

    print(data)


    new_product = product_model.Products(
        product_id = p_id.lower(),
        name = p_name.lower(),
        category = category.lower(),
        description = descp.lower(),
        price = price,
        quantity = quantity,
        img_url = image_urls
    )
    db.add(new_product)
    db.commit() 
    db.refresh(new_product)

    return {'success': True}

@app.get("/signup/verify")
def verify():
    return RedirectResponse(url="/static/verify.html", status_code=302)

@app.post("/signup/verify")
def email_verify(request: Request, otp:str = Form(...), db: Session = Depends(get_db)):
    token = request.cookies.get("access_token")
    print(token)
    try:
        payload = decode_verification_token(token)
        print(payload)
        user_id = payload["user_id"]
    
        user_opt = otp
        user = db.query(cr_acc_model.CreateAccount).filter(cr_acc_model.CreateAccount.id == user_id).first()
        db_otp = user.otp
        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        if db_otp!= user_opt:
            raise HTTPException(status_code=400, detail="OTP not matched")

        user.is_verified = True
        user.is_active = True
        user.otp = None  

        db.commit()
        db.refresh(user)

        return {"success": True}
    
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid or expired verification token")

@app.get('/signup/resend-otp')
def resend():
    return 'done'

@app.post("/signup/resend-otp")
def resend_otp(
    request: Request,
    db: Session = Depends(get_db)
):
    token = request.cookies.get("access_token")
    print("Token:", token)

    if not token:
        raise HTTPException(status_code=401, detail="Access token missing")

    try:

        payload = decode_verification_token(token)
        print("Payload:", payload)

        user_id = payload.get("user_id")
        if not user_id:
            raise HTTPException(status_code=401, detail="Invalid token payload")

        user = (
            db.query(cr_acc_model.CreateAccount)
            .filter(cr_acc_model.CreateAccount.id == user_id)
            .first()
        )

        if not user:
            raise HTTPException(status_code=404, detail="User not found")


        otp = ''.join(secrets.choice(string.digits) for _ in range(6))
        user.otp = otp
        db.commit()

        server = smtplib.SMTP("smtp.gmail.com", 587)
        server.starttls()
        server.login(
            "aditver135@gmail.com",
            "nuev nssg tofb xlcr"  
        )

        msg = EmailMessage()
        msg["Subject"] = "OTP Verification"
        msg["From"] = "aditver135@gmail.com"
        msg["To"] = user.email
        msg.set_content(f"Your OTP is: {otp}")

        server.send_message(msg)
        server.quit()

        print("OTP resent successfully")

        return {"success": True}

    except HTTPException:
        raise  
    except Exception as e:
        print("Unexpected error:", e)
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired verification token"
        )

        

@app.post("/reset_password")
def reset_password(data: Reset_password, db: Session=Depends(get_db)):
    digits = string.digits
    otp = ''
    for x in range(6):
        otp = otp + secrets.choice(digits)

    sever = smtplib.SMTP('smtp.gmail.com', 587)
    sever.starttls()
    sever.login('aditver135@gmail.com','fbpx bgjx ngvy kvoj')
    from_mail = 'aditver135@gmail.com'
    to_mail = data.email

    msg = EmailMessage()
    msg['Subject'] = "OTP Verification"
    msg['From'] = from_mail
    msg['To'] = to_mail
    msg.set_content("Your OTP is: " + otp)
    sever.send_message(msg)
    sever.quit()

    user = db.query(cr_acc_model.CreateAccount).filter(cr_acc_model.CreateAccount.email == data.email).first()
    user.otp = otp

    password = hash_password(data.new_password)

    if user.otp == data.otp:
        user.password = password
    else:
        raise HTTPException(status_code=400, detail="Password reseted")
    return None

@app.post("/cart/add")
def add_cart(
    data: CartAddRequest,
    request: Request,
    db: Session = Depends(get_db)
):
    token = request.cookies.get("access_token")
    if not token:
        raise HTTPException(status_code=401, detail="Not logged in")

    payload = decode_token(token)
    user_id = payload["user_id"]

    item = (
        db.query(cart_model.Cart)
        .filter(
            cart_model.Cart.user_id == user_id,
            cart_model.Cart.product_id == data.product_id
        )
        .first()
    )

    if item:
        item.quantity += data.quantity
    else:
        item = cart_model.Cart(
            user_id=user_id,
            product_id=data.product_id,
            quantity=data.quantity
        )
        db.add(item)

    db.commit()
    db.refresh(item)

    return {"success": True}


@app.get('/cart')
def cart():
    return RedirectResponse(url="/static/cart.html", status_code=302)

@app.get("/api/cart")
def cart(request: Request, db: Session = Depends(get_db)):
    token = request.cookies.get("access_token")
    try:
        payload = decode_token(token)
        user_id = payload["user_id"]
        items = db.query(cart_model.Cart).filter(cart_model.Cart.user_id == user_id).all()

        reponse = []

        for x in items:
            url = db.query(product_model.Products).filter(product_model.Products.id == x.product_id).first()
            reponse.append({
            "name": url.name,
            "price": url.price,
            "quantity": x.quantity,
            "img_url": url.img_url[0]
            })
        
        return reponse
        
        
    except HTTPException:
        raise  
    except Exception as e:
        print("Unexpected error:", e)
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired verification token"
        )
    
@app.get("/profile")
def profile(request: Request, db: Session = Depends(get_db)):
    access_token = request.cookies.get("access_token")

    try:
        if not access_token:
            raise InvalidTokenError("Missing access token")

        payload = decode_token(access_token)

        profile = db.query(profile_model.Profile).filter(
            profile_model.Profile.customer_id == payload["user_id"]
        ).first()
        print()
        return {
            "name": profile.name,
            "email": profile.email,
            "gender": profile.gender if profile else "",
            "phone": profile.phone if profile else "",
            "add1": profile.address_1 if profile else "",
            "add2": profile.address_2 if profile else "",
            "add3": profile.address_3 if profile else "",
            "add4": profile.address_4 if profile else "",
            "add5": profile.address_5 if profile else "",
            }


    except HTTPException:
        raise  
    except Exception as e:
        print("Unexpected error:", e)
    
@app.post('/api/profile')
def post_profile(
    request: Request,
    phone: Optional[str] = Form(None),
    gender: str = Form(...),
    add1: Optional[str] = Form(None),
    add2: Optional[str] = Form(None),
    add3: Optional[str] = Form(None),
    add4: Optional[str] = Form(None),
    add5: Optional[str] = Form(None),
    db: Session = Depends(get_db)
):
    token = request.cookies.get("access_token")

    try:
        payload = decode_token(token)
        
        user = db.query(cr_acc_model.CreateAccount).filter(cr_acc_model.CreateAccount.id == payload["user_id"]).first()
        db.query(profile_model.Profile).filter(profile_model.Profile.customer_id == payload["user_id"]).update({
            profile_model.Profile.customer_id: user.id,
            profile_model.Profile.name: user.name,
            profile_model.Profile.gender: gender,
            profile_model.Profile.email: user.email,
            profile_model.Profile.phone: phone,
            profile_model.Profile.address_1: add1,
            profile_model.Profile.address_2: add2,
            profile_model.Profile.address_3: add3,
            profile_model.Profile.address_4: add4,
            profile_model.Profile.address_5: add5
        })
        
        db.commit()


        return {'success': True}
    
        
    except HTTPException:
        raise  
    except Exception as e:
        print("Unexpected error:", e)
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired verification token"
        )


@app.get("/go/product/{product_id}")
def redirect_to_product(product_id: str):
    return RedirectResponse(
        url=f"/static/product_detail.html?id={product_id}",
        status_code=302
    )

    
@app.get("/product/{product_id}")
def get_product_detail(product_id: str, db: Session = Depends(get_db)):

    product = db.query(product_model.Products).filter(
        product_model.Products.product_id == product_id
    ).first()

    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    return {
        "id": product.id,
        "product_id": product.product_id,
        "name": product.name,
        "category": product.category,
        "description": product.description,
        "price": product.price,
        "quantity": product.quantity,
        "images": product.img_url,     
        "in_stock": product.quantity > 0
    }

@app.get('/checkout')
def checkout():
    return RedirectResponse(url='/static/checkout.html', status_code=302)

@app.get('/check_out')
def check_out(request: Request, db: Session = Depends(get_db)):
    token = request.cookies.get("access_token")

    try:
        payload = decode_token(token)
        items = db.query(cart_model.Cart).filter(cart_model.Cart.user_id == payload['user_id']).all()
        
        response = []
        

        for x in items:
            products = db.query(product_model.Products).filter(product_model.Products.id == x.product_id).first()
            response.append({
            "name": products.name,
            "price": products.price,
            "quantity": x.quantity,
            "url": products.img_url[0]
            })

        return response

    except HTTPException:
        raise  
    except Exception as e:
        print("Unexpected error:", e)
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired verification token"
        )
    
@app.post('/place_order')
def placeorder(request: Request, bill: Billing, db: Session = Depends(get_db)):
    token = request.cookies.get("access_token")

    try:
        payload = decode_token(token)
        items = db.query(cart_model.Cart).filter(cart_model.Cart.user_id == payload['user_id']).all()
        profile = db.query(profile_model.Profile).filter(profile_model.Profile.customer_id == payload["user_id"]).first()
        
        response = []

        base = datetime.now().strftime("#%H%M%S%d%m%Y")

        random_suffix = str(random.randint(0, 999)).zfill(3)
        order_id = f"{base}{random_suffix}"

        for x in items:
            products = db.query(product_model.Products).filter(product_model.Products.id == x.product_id).first()
            response.append(products.product_id)

        data = bill.model_dump()
        address = data["address"]
        mode = data["payment_mode"]

        print(data)
        new_order = order_model.Orders(
            order_id = order_id,
            user_id = profile.customer_id,
            name = profile.name,
            email = profile.email,
            product_ids = response,
            phone_no = profile.phone,
            address = address,
            mode = mode
        )

        db.add(new_order)
        db.commit()
        db.refresh(new_order)

        return {'success': True}

    except HTTPException:
        raise  
    except Exception as e:
        print("Unexpected error:", e)
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired verification token"
        )
    
@app.get('/orderconfirm')
def order_confirm():
    return RedirectResponse(url='/static/order_confirmation.html',status_code=302)

@app.get('/wishlist')
def wishlist(db: Session = Depends(get_db)):
    pass

@app.post("/auth/refresh")
def refresh_token(
    request: Request,
    response: Response,
    db: Session = Depends(get_db)
):
    refresh_token = request.cookies.get("refresh_token")

    if not refresh_token:
        raise HTTPException(status_code=401, detail="No refresh token")

    token_record = (
        db.query(refresh_token_model.RefreshToken)
        .filter(refresh_token_model.RefreshToken.token_hash == refresh_token)
        .first()
    )

    if not token_record:
        raise HTTPException(status_code=401, detail="Invalid refresh token")

    user = (
        db.query(cr_acc_model.CreateAccount)
        .filter(cr_acc_model.CreateAccount.id == token_record.user_id)
        .first()
    )

    if not user:
        raise HTTPException(status_code=401, detail="User not found")

    payload = {
        "user_id": user.id,
        "email": user.email,
        "role": user.role
    }

    new_access_token = encode_token(payload)

    response.set_cookie(
        key="access_token",
        value=new_access_token,
        httponly=True,
        secure=False,      
        samesite="lax",
        path="/"
    )

    return {"success": True}
