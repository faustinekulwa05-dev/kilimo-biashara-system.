from fastapi import FastAPI, HTTPException, Depends, UploadFile, File, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from pydantic import BaseModel
from app.database import get_db_connection
from datetime import datetime, timedelta
from jose import JWTError, jwt
import bcrypt
import mysql.connector
import os
import shutil
from dotenv import load_dotenv
from fastapi.responses import PlainTextResponse, FileResponse
import qrcode

# KAZI ZA NOTIFICATIONS
def send_notification_to_user(user_id: int, message: str):
    """Inatuma taarifa kwa mtumiaji (inaweka kwenye jedwali la notifications)."""
    conn = get_db_connection()
    if not conn:
        return
    try:
        cursor = conn.cursor()
        cursor.execute("INSERT INTO notifications (user_id, message) VALUES (%s, %s)", (user_id, message))
        conn.commit()
        cursor.close()
    except Exception as e:
        print(f"Hitilafu ya kutuma taarifa: {e}")
    finally:
        conn.close()

load_dotenv()

app = FastAPI(title="Kilimo Biashara System API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:5500", "http://localhost:5500"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

SECRET_KEY = "siri_yangu_ya_mfumo_2024_ambayo_ni_ndefu_sana"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

# MUUNDO WA DATA (Pydantic Models)
class UserRegister(BaseModel):
    nida_number: str
    first_name: str
    last_name: str
    phone_number: str
    role: str
    password: str
    location_ward: str
    location_district: str

class FarmRegister(BaseModel):
    user_id: int
    crop_type: str
    size_hectares: float
    latitude: float
    longitude: float

class GroupCreate(BaseModel):
    group_name: str
    district: str
    ward: str
    constitution_url: str = None
    business_plan_url: str = None

class AddMember(BaseModel):
    user_id: int

class HarvestRegister(BaseModel):
    group_id: int
    crop_type: str
    quantity_kg: float
    quality_grade: str = "A"
    harvest_date: str

class ProductRegister(BaseModel):
    group_id: int
    product_name: str
    raw_material: str
    quantity_produced: float
    unit: str = "kg"
    production_date: str
    batch_number: str

class LoanApply(BaseModel):
    group_id: int
    amount: float
    duration_months: int
    interest_rate: float = 5.00

class InsuranceApply(BaseModel):
    group_id: int
    crop_type: str
    area_hectares: float
    sum_insured: float
    start_date: str
    end_date: str

class OrderCreate(BaseModel):
    buyer_id: int
    product_id: int
    quantity: float

# KAZI YA TOKEN
def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


# API ZA MSINGI
@app.get("/")
def read_root():
    return {"message": "Mfumo wa Kilimo Biashara uko hewani!"}

@app.post("/register")
def register_user(user: UserRegister):
    conn = get_db_connection()
    if not conn:
        raise HTTPException(status_code=500, detail="Database imefeli")
    cursor = conn.cursor()
    hashed_password = bcrypt.hashpw(user.password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    sql = """INSERT INTO users (nida_number, first_name, last_name, phone_number, role, password_hash, location_ward, location_district) 
             VALUES (%s, %s, %s, %s, %s, %s, %s, %s)"""
    values = (user.nida_number, user.first_name, user.last_name, user.phone_number, user.role, hashed_password, user.location_ward, user.location_district)
    try:
        cursor.execute(sql, values)
        conn.commit()
        return {"message": "Mtumiaji amesajiliwa kwa mafanikio!", "user_id": cursor.lastrowid}
    except mysql.connector.Error as err:
        conn.rollback()
        raise HTTPException(status_code=400, detail=f"Hitilafu: {err}")
    finally:
        cursor.close()
        conn.close()

@app.post("/login")
def login(form_data: OAuth2PasswordRequestForm = Depends()):
    conn = get_db_connection()
    if not conn:
        raise HTTPException(status_code=500, detail="Database imefeli")
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM users WHERE phone_number = %s OR nida_number = %s", (form_data.username, form_data.username))
    user = cursor.fetchone()
    cursor.close()
    conn.close()
    if not user:
        raise HTTPException(status_code=401, detail="Mtumiaji hajapatikana")
    if not bcrypt.checkpw(form_data.password.encode('utf-8'), user['password_hash'].encode('utf-8')):
        raise HTTPException(status_code=401, detail="Neno la siri si sahihi")
    access_token = create_access_token(data={"sub": user['phone_number'], "role": user['role']})
    return {"access_token": access_token, "token_type": "bearer", "role": user['role']}


# API ZA SHAMBA (FARMS)
@app.post("/farms/register")
def register_farm(farm: FarmRegister, token: str = Depends(oauth2_scheme)):
    conn = get_db_connection()
    if not conn:
        raise HTTPException(status_code=500, detail="Database imefeli")
    cursor = conn.cursor(dictionary=True)
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        if payload.get("role") not in ["extension_officer", "admin"]:
            raise HTTPException(status_code=403, detail="Hauna ruhusa. Ni Afisa Ugani pekee.")
    except JWTError:
        raise HTTPException(status_code=401, detail="Token si sahihi au imeisha muda")
    sql = """INSERT INTO farms (user_id, crop_type, size_hectares, latitude, longitude) VALUES (%s, %s, %s, %s, %s)"""
    values = (farm.user_id, farm.crop_type, farm.size_hectares, farm.latitude, farm.longitude)
    try:
        cursor.execute(sql, values)
        conn.commit()
        return {"message": "Shamba limesajiliwa kwa mafanikio!", "farm_id": cursor.lastrowid}
    except mysql.connector.Error as err:
        conn.rollback()
        raise HTTPException(status_code=400, detail=f"Hitilafu: {err}")
    finally:
        cursor.close()
        conn.close()

@app.post("/farms/{farm_id}/upload-image")
def upload_farm_image(farm_id: int, file: UploadFile = File(...), token: str = Depends(oauth2_scheme)):
    conn = get_db_connection()
    if not conn:
        raise HTTPException(status_code=500, detail="Database imefeli")
    cursor = conn.cursor(dictionary=True)
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        if payload.get("role") not in ["extension_officer", "admin"]:
            raise HTTPException(status_code=403, detail="Hauna ruhusa.")
    except JWTError:
        raise HTTPException(status_code=401, detail="Token si sahihi au imeisha muda")
    cursor.execute("SELECT * FROM farms WHERE farm_id = %s", (farm_id,))
    farm = cursor.fetchone()
    if not farm:
        raise HTTPException(status_code=404, detail="Shamba halijapatikana")
    file_location = f"uploads/farm_{farm_id}_{file.filename}"
    with open(file_location, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    cursor.execute("UPDATE farms SET image_url = %s WHERE farm_id = %s", (file_location, farm_id))
    conn.commit()
    cursor.close()
    conn.close()
    return {"message": "Picha imepakiwa kwa mafanikio!", "image_url": file_location}


# API ZA WATUMIAJI (USERS) - Admin pekee
@app.get("/users")
def get_users(token: str = Depends(oauth2_scheme)):
    conn = get_db_connection()
    if not conn:
        raise HTTPException(status_code=500, detail="Database imefeli")
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        if payload.get("role") not in ["admin"]:
            raise HTTPException(status_code=403, detail="Hauna ruhusa. Ni Admin pekee.")
    except JWTError:
        raise HTTPException(status_code=401, detail="Token si sahihi au imeisha muda")
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT user_id, first_name, last_name, phone_number, role, location_district FROM users")
    users = cursor.fetchall()
    cursor.close()
    conn.close()
    return users



@app.get("/users/{user_id}/groups")
def get_user_groups(user_id: int, token: str = Depends(oauth2_scheme)):
    conn = get_db_connection()
    if not conn:
        raise HTTPException(status_code=500, detail="Database imefeli")
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        if payload.get("role") not in ["admin", "farmer"]:
            raise HTTPException(status_code=403, detail="Hauna ruhusa.")
    except JWTError:
        raise HTTPException(status_code=401, detail="Token si sahihi au imeisha muda")
    cursor = conn.cursor(dictionary=True)
    sql = """SELECT fg.group_id, fg.group_name, fg.district, fg.ward FROM group_members gm JOIN farmer_groups fg ON gm.group_id = fg.group_id WHERE gm.user_id = %s"""
    cursor.execute(sql, (user_id,))
    groups = cursor.fetchall()
    cursor.close()
    conn.close()
    return groups

@app.get("/contracts")
def get_contracts(token: str = Depends(oauth2_scheme)):
    conn = get_db_connection()
    if not conn:
        raise HTTPException(status_code=500, detail="Database imefeli")
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        if payload.get("role") not in ["admin", "buyer"]:
            raise HTTPException(status_code=403, detail="Hauna ruhusa.")
    except JWTError:
        raise HTTPException(status_code=401, detail="Token si sahihi au imeisha muda")
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM contracts")
    contracts = cursor.fetchall()
    cursor.close()
    conn.close()
    return contracts


# API ZA VIKUNDI (GROUPS)
@app.post("/groups/create")
def create_group(group: GroupCreate, token: str = Depends(oauth2_scheme)):
    conn = get_db_connection()
    if not conn:
        raise HTTPException(status_code=500, detail="Database imefeli")
    cursor = conn.cursor(dictionary=True)
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        if payload.get("role") not in ["admin", "extension_officer"]:
            raise HTTPException(status_code=403, detail="Hauna ruhusa.")
    except JWTError:
        raise HTTPException(status_code=401, detail="Token si sahihi au imeisha muda")
    sql = """INSERT INTO farmer_groups (group_name, district, ward, constitution_url, business_plan_url) VALUES (%s, %s, %s, %s, %s)"""
    values = (group.group_name, group.district, group.ward, group.constitution_url, group.business_plan_url)
    try:
        cursor.execute(sql, values)
        conn.commit()
        return {"message": "Kikundi kimeundwa kwa mafanikio!", "group_id": cursor.lastrowid}
    except mysql.connector.Error as err:
        conn.rollback()
        raise HTTPException(status_code=400, detail=f"Hitilafu: {err}")
    finally:
        cursor.close()
        conn.close()


@app.get("/groups")
def get_groups(token: str = Depends(oauth2_scheme)):
    conn = get_db_connection()
    if not conn:
        raise HTTPException(status_code=500, detail="Database imefeli")
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        if payload.get("role") not in ["admin", "extension_officer", "farmer"]:
            raise HTTPException(status_code=403, detail="Hauna ruhusa.")
    except JWTError:
        raise HTTPException(status_code=401, detail="Token si sahihi au imeisha muda")
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM farmer_groups")
    groups = cursor.fetchall()
    cursor.close()
    conn.close()
    return groups

@app.post("/groups/{group_id}/add-member")
def add_group_member(group_id: int, member: AddMember, token: str = Depends(oauth2_scheme)):
    conn = get_db_connection()
    if not conn:
        raise HTTPException(status_code=500, detail="Database imefeli")
    cursor = conn.cursor(dictionary=True)
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        if payload.get("role") not in ["admin", "extension_officer"]:
            raise HTTPException(status_code=403, detail="Hauna ruhusa.")
    except JWTError:
        raise HTTPException(status_code=401, detail="Token si sahihi au imeisha muda")
    cursor.execute("SELECT * FROM farmer_groups WHERE group_id = %s", (group_id,))
    group = cursor.fetchone()
    if not group:
        raise HTTPException(status_code=404, detail="Kikundi hakijapatikana")
    cursor.execute("SELECT * FROM users WHERE user_id = %s AND role = 'farmer'", (member.user_id,))
    farmer = cursor.fetchone()
    if not farmer:
        raise HTTPException(status_code=404, detail="Mkulima hajapatikana au si farmer")
    sql = "INSERT INTO group_members (group_id, user_id) VALUES (%s, %s)"
    try:
        cursor.execute(sql, (group_id, member.user_id))
        conn.commit()
        return {"message": "Mkulima ameongezwa kwenye kikundi kwa mafanikio!"}
    except mysql.connector.Error as err:
        conn.rollback()
        raise HTTPException(status_code=400, detail=f"Hitilafu: {err}")
    finally:
        cursor.close()
        conn.close()
        

@app.get("/groups/{group_id}/members")
def get_group_members(group_id: int, token: str = Depends(oauth2_scheme)):
    conn = get_db_connection()
    if not conn:
        raise HTTPException(status_code=500, detail="Database imefeli")
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        if payload.get("role") not in ["admin", "extension_officer"]:
            raise HTTPException(status_code=403, detail="Hauna ruhusa.")
    except JWTError:
        raise HTTPException(status_code=401, detail="Token si sahihi au imeisha muda")
    cursor = conn.cursor(dictionary=True)
    sql = """SELECT u.user_id, u.first_name, u.last_name, u.phone_number FROM group_members gm JOIN users u ON gm.user_id = u.user_id WHERE gm.group_id = %s"""
    cursor.execute(sql, (group_id,))
    members = cursor.fetchall()
    cursor.close()
    conn.close()
    return members


# API ZA MAVUNO (HARVESTS)
@app.post("/harvests/register")
def register_harvest(harvest: HarvestRegister, token: str = Depends(oauth2_scheme)):
    conn = get_db_connection()
    if not conn:
        raise HTTPException(status_code=500, detail="Database imefeli")
    cursor = conn.cursor(dictionary=True)
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        if payload.get("role") not in ["admin", "extension_officer", "farmer"]:
            raise HTTPException(status_code=403, detail="Hauna ruhusa.")
    except JWTError:
        raise HTTPException(status_code=401, detail="Token si sahihi au imeisha muda")
    cursor.execute("SELECT * FROM farmer_groups WHERE group_id = %s", (harvest.group_id,))
    group = cursor.fetchone()
    if not group:
        raise HTTPException(status_code=404, detail="Kikundi hakijapatikana")
    sql = """INSERT INTO harvests (group_id, crop_type, quantity_kg, quality_grade, harvest_date) VALUES (%s, %s, %s, %s, %s)"""
    values = (harvest.group_id, harvest.crop_type, harvest.quantity_kg, harvest.quality_grade, harvest.harvest_date)
    try:
        cursor.execute(sql, values)
        conn.commit()
        return {"message": "Mavuno yamesajiliwa kwa mafanikio!", "harvest_id": cursor.lastrowid}
    except mysql.connector.Error as err:
        conn.rollback()
        raise HTTPException(status_code=400, detail=f"Hitilafu: {err}")
    finally:
        cursor.close()
        conn.close()


@app.get("/harvests")
def get_harvests(token: str = Depends(oauth2_scheme)):
    conn = get_db_connection()
    if not conn:
        raise HTTPException(status_code=500, detail="Database imefeli")
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        if payload.get("role") not in ["admin", "extension_officer", "farmer"]:
            raise HTTPException(status_code=403, detail="Hauna ruhusa.")
    except JWTError:
        raise HTTPException(status_code=401, detail="Token si sahihi au imeisha muda")
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM harvests")
    harvests = cursor.fetchall()
    cursor.close()
    conn.close()
    return harvests


# API ZA BIDHAA (PROCESSED PRODUCTS)
@app.post("/products/register")
def register_product(product: ProductRegister, token: str = Depends(oauth2_scheme)):
    conn = get_db_connection()
    if not conn:
        raise HTTPException(status_code=500, detail="Database imefeli")
    cursor = conn.cursor(dictionary=True)
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        if payload.get("role") not in ["admin", "extension_officer", "farmer"]:
            raise HTTPException(status_code=403, detail="Hauna ruhusa.")
    except JWTError:
        raise HTTPException(status_code=401, detail="Token si sahihi au imeisha muda")
    cursor.execute("SELECT * FROM farmer_groups WHERE group_id = %s", (product.group_id,))
    group = cursor.fetchone()
    if not group:
        raise HTTPException(status_code=404, detail="Kikundi hakijapatikana")
    sql = """INSERT INTO processed_products (group_id, product_name, raw_material, quantity_produced, unit, production_date, batch_number) VALUES (%s, %s, %s, %s, %s, %s, %s)"""
    values = (product.group_id, product.product_name, product.raw_material, product.quantity_produced, product.unit, product.production_date, product.batch_number)
    try:
        cursor.execute(sql, values)
        conn.commit()
        return {"message": "Bidhaa imesajiliwa kwa mafanikio!", "product_id": cursor.lastrowid}
    except mysql.connector.Error as err:
        conn.rollback()
        raise HTTPException(status_code=400, detail=f"Hitilafu: {err}")
    finally:
        cursor.close()
        conn.close()



@app.get("/products")
def get_products(token: str = Depends(oauth2_scheme)):
    conn = get_db_connection()
    if not conn:
        raise HTTPException(status_code=500, detail="Database imefeli")
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        if payload.get("role") not in ["admin", "farmer", "buyer"]:
            raise HTTPException(status_code=403, detail="Hauna ruhusa.")
    except JWTError:
        raise HTTPException(status_code=401, detail="Token si sahihi au imeisha muda")
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM processed_products")
    products = cursor.fetchall()
    cursor.close()
    conn.close()
    return products


# API ZA ESCROW
@app.post("/escrow/deposit/{contract_id}")
def deposit_to_escrow(contract_id: int, token: str = Depends(oauth2_scheme)):
    conn = get_db_connection()
    if not conn:
        raise HTTPException(status_code=500, detail="Database imefeli")
    cursor = conn.cursor(dictionary=True)
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        if payload.get("role") not in ["buyer", "admin"]:
            raise HTTPException(status_code=403, detail="Hauna ruhusa.")
    except JWTError:
        raise HTTPException(status_code=401, detail="Token si sahihi au imeisha muda")
    cursor.execute("SELECT * FROM contracts WHERE contract_id = %s", (contract_id,))
    contract = cursor.fetchone()
    if not contract:
        raise HTTPException(status_code=404, detail="Mkataba haupatikani")
    if contract['status'] != 'pending':
        raise HTTPException(status_code=400, detail="Mkataba huu tayari umeshalipiwa")
    sql = "INSERT INTO escrow_transactions (contract_id, amount, transaction_type, status) VALUES (%s, %s, 'deposit', 'success')"
    cursor.execute(sql, (contract_id, contract['total_amount']))
    cursor.execute("UPDATE contracts SET status = 'funded' WHERE contract_id = %s", (contract_id,))
    conn.commit()
    cursor.close()
    conn.close()
    return {"message": "Pesa imewekwa kwenye Escrow kwa mafanikio!", "amount": contract['total_amount']}

@app.post("/escrow/release/{contract_id}")
def release_escrow(contract_id: int, token: str = Depends(oauth2_scheme)):
    conn = get_db_connection()
    if not conn:
        raise HTTPException(status_code=500, detail="Database imefeli")
    cursor = conn.cursor(dictionary=True)
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        if payload.get("role") not in ["admin"]:
            raise HTTPException(status_code=403, detail="Hauna ruhusa. Ni Admin pekee.")
    except JWTError:
        raise HTTPException(status_code=401, detail="Token si sahihi au imeisha muda")
    cursor.execute("SELECT * FROM contracts WHERE contract_id = %s", (contract_id,))
    contract = cursor.fetchone()
    if not contract:
        raise HTTPException(status_code=404, detail="Mkataba haupatikani")
    if contract['status'] != 'funded':
        raise HTTPException(status_code=400, detail="Pesa haijawekwa kwenye Escrow")
    sql = "INSERT INTO escrow_transactions (contract_id, amount, transaction_type, status) VALUES (%s, %s, 'release', 'success')"
    cursor.execute(sql, (contract_id, contract['total_amount']))
    cursor.execute("UPDATE contracts SET status = 'completed' WHERE contract_id = %s", (contract_id,))
    conn.commit()
    
     # Tuma taarifa kwa mkulima (kwa mfano, user_id = 1)
    send_notification_to_user(1, f"Hongera! Malipo ya TZS {contract['total_amount']} yametolewa kwa kikundi chako.")
    cursor.close()
    conn.close()
    return {"message": "Pesa imetolewa kwa mkulima kwa mafanikio!", "amount": contract['total_amount']}

@app.get("/escrow/transactions")
def get_escrow_transactions(token: str = Depends(oauth2_scheme)):
    conn = get_db_connection()
    if not conn:
        raise HTTPException(status_code=500, detail="Database imefeli")
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        if payload.get("role") not in ["admin", "buyer"]:
            raise HTTPException(status_code=403, detail="Hauna ruhusa.")
    except JWTError:
        raise HTTPException(status_code=401, detail="Token si sahihi au imeisha muda")
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM escrow_transactions")
    transactions = cursor.fetchall()
    cursor.close()
    conn.close()
    return transactions


# API ZA MIKOPO (LOANS)
@app.post("/loans/apply")
def apply_loan(loan: LoanApply, token: str = Depends(oauth2_scheme)):
    conn = get_db_connection()
    if not conn:
        raise HTTPException(status_code=500, detail="Database imefeli")
    cursor = conn.cursor(dictionary=True)
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        if payload.get("role") not in ["admin", "extension_officer", "farmer"]:
            raise HTTPException(status_code=403, detail="Hauna ruhusa.")
    except JWTError:
        raise HTTPException(status_code=401, detail="Token si sahihi au imeisha muda")
    cursor.execute("SELECT * FROM farmer_groups WHERE group_id = %s", (loan.group_id,))
    group = cursor.fetchone()
    if not group:
        raise HTTPException(status_code=404, detail="Kikundi hakijapatikana")
    sql = """INSERT INTO loans (group_id, amount, interest_rate, duration_months) VALUES (%s, %s, %s, %s)"""
    values = (loan.group_id, loan.amount, loan.interest_rate, loan.duration_months)
    try:
        cursor.execute(sql, values)
        conn.commit()
        return {"message": "Ombi la mkopo limewasilishwa!", "loan_id": cursor.lastrowid}
    except mysql.connector.Error as err:
        conn.rollback()
        raise HTTPException(status_code=400, detail=f"Hitilafu: {err}")
    finally:
        cursor.close()
        conn.close()


@app.get("/loans")
def get_loans(token: str = Depends(oauth2_scheme)):
    conn = get_db_connection()
    if not conn:
        raise HTTPException(status_code=500, detail="Database imefeli")
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        if payload.get("role") not in ["admin", "farmer"]:
            raise HTTPException(status_code=403, detail="Hauna ruhusa.")
    except JWTError:
        raise HTTPException(status_code=401, detail="Token si sahihi au imeisha muda")
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM loans")
    loans = cursor.fetchall()
    cursor.close()
    conn.close()
    return loans


@app.put("/loans/{loan_id}/approve")
def approve_loan(loan_id: int, token: str = Depends(oauth2_scheme)):
    conn = get_db_connection()
    if not conn:
        raise HTTPException(status_code=500, detail="Database imefeli")
    cursor = conn.cursor(dictionary=True)
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        if payload.get("role") not in ["admin"]:
            raise HTTPException(status_code=403, detail="Hauna ruhusa. Ni Admin pekee.")
    except JWTError:
        raise HTTPException(status_code=401, detail="Token si sahihi au imeisha muda")
    cursor.execute("SELECT * FROM loans WHERE loan_id = %s", (loan_id,))
    loan = cursor.fetchone()
    if not loan:
        raise HTTPException(status_code=404, detail="Mkopo haupatikani")
    if loan['status'] != 'pending':
        raise HTTPException(status_code=400, detail="Mkopo huu tayari umeshughulikiwa")
    cursor.execute("UPDATE loans SET status = 'approved', approved_at = NOW() WHERE loan_id = %s", (loan_id,))
    conn.commit()
    
    # Tuma taarifa kwa mkulima (kwa mfano, user_id = 1)
    send_notification_to_user(1, f"Mkopo wako wa TZS {loan['amount']} umeidhinishwa!")
    cursor.close()
    conn.close()
    return {"message": "Mkopo umeidhinishwa!"}


@app.put("/loans/{loan_id}/repay")
def repay_loan(loan_id: int, token: str = Depends(oauth2_scheme)):
    conn = get_db_connection()
    if not conn:
        raise HTTPException(status_code=500, detail="Database imefeli")
    cursor = conn.cursor(dictionary=True)
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        if payload.get("role") != "admin":
            raise HTTPException(status_code=403, detail="Ni Admin pekee.")
    except JWTError:
        raise HTTPException(status_code=401, detail="Token si sahihi.")
    cursor.execute("SELECT * FROM loans WHERE loan_id = %s", (loan_id,))
    loan = cursor.fetchone()
    if not loan:
        raise HTTPException(status_code=404, detail="Mkopo haupatikani.")
    if loan['status'] != 'approved':
        raise HTTPException(status_code=400, detail="Mkopo haujaIdhinishwa au umeshalipwa.")
    cursor.execute("UPDATE loans SET status = 'repaid' WHERE loan_id = %s", (loan_id,))
    conn.commit()
    cursor.close()
    conn.close()
    return {"message": "Mkopo umewekwa alama kuwa umelipwa!"}


# API ZA BIMA (INSURANCE)
@app.post("/insurance/apply")
def apply_insurance(policy: InsuranceApply, token: str = Depends(oauth2_scheme)):
    conn = get_db_connection()
    if not conn:
        raise HTTPException(status_code=500, detail="Database imefeli")
    cursor = conn.cursor(dictionary=True)
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        if payload.get("role") not in ["admin", "extension_officer", "farmer"]:
            raise HTTPException(status_code=403, detail="Hauna ruhusa.")
    except JWTError:
        raise HTTPException(status_code=401, detail="Token si sahihi au imeisha muda")
    cursor.execute("SELECT * FROM farmer_groups WHERE group_id = %s", (policy.group_id,))
    group = cursor.fetchone()
    if not group:
        raise HTTPException(status_code=404, detail="Kikundi hakijapatikana")
    premium = policy.sum_insured * 0.05
    sql = """INSERT INTO insurance_policies (group_id, crop_type, area_hectares, sum_insured, premium_amount, start_date, end_date) VALUES (%s, %s, %s, %s, %s, %s, %s)"""
    values = (policy.group_id, policy.crop_type, policy.area_hectares, policy.sum_insured, premium, policy.start_date, policy.end_date)
    try:
        cursor.execute(sql, values)
        conn.commit()
        
        # Tuma taarifa kwa mkulima (kwa mfano, user_id = 1)
        send_notification_to_user(1, f"Bima yako ya {policy.crop_type} imeanza. Premium: TZS {premium}.")
        return {"message": "Ombi la bima limewasilishwa!", "policy_id": cursor.lastrowid, "premium_amount": premium}
    except mysql.connector.Error as err:
        conn.rollback()
        raise HTTPException(status_code=400, detail=f"Hitilafu: {err}")
    finally:
        cursor.close()
        conn.close()

# API ZA BIMA (INSURANCE)
@app.get("/insurance")
def get_insurance(token: str = Depends(oauth2_scheme)):
    conn = get_db_connection()
    if not conn:
        raise HTTPException(status_code=500, detail="Database imefeli")
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        if payload.get("role") not in ["admin", "farmer"]:
            raise HTTPException(status_code=403, detail="Hauna ruhusa.")
    except JWTError:
        raise HTTPException(status_code=401, detail="Token si sahihi au imeisha muda")
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM insurance_policies")
    policies = cursor.fetchall()
    cursor.close()
    conn.close()
    return policies


# API ZA CREDIT SCORE
@app.get("/groups/{group_id}/credit-score")
def get_credit_score(group_id: int, token: str = Depends(oauth2_scheme)):
    conn = get_db_connection()
    if not conn:
        raise HTTPException(status_code=500, detail="Database imefeli")
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        if payload.get("role") not in ["admin", "buyer"]:
            raise HTTPException(status_code=403, detail="Hauna ruhusa.")
    except JWTError:
        raise HTTPException(status_code=401, detail="Token si sahihi au imeisha muda")
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT COUNT(*) as total FROM harvests WHERE group_id = %s", (group_id,))
    harvests = cursor.fetchone()['total']
    cursor.execute("SELECT COUNT(*) as total FROM processed_products WHERE group_id = %s", (group_id,))
    products = cursor.fetchone()['total']
    cursor.execute("SELECT COUNT(*) as total FROM loans WHERE group_id = %s AND status = 'repaid'", (group_id,))
    repaid_loans = cursor.fetchone()['total']
    cursor.execute("SELECT COUNT(*) as total FROM insurance_policies WHERE group_id = %s", (group_id,))
    insurance = cursor.fetchone()['total']
    cursor.close()
    conn.close()
    score = (harvests * 10) + (products * 10) + (repaid_loans * 20) + (insurance * 15)
    return {"group_id": group_id, "harvests": harvests, "products": products, "repaid_loans": repaid_loans, "insurance": insurance, "credit_score": score}


# API ZA QR CODE NA MSIMBOPAU
@app.get("/products/{product_id}/qrcode")
def generate_qr_code(product_id: int, token: str = Depends(oauth2_scheme)):
    conn = get_db_connection()
    if not conn:
        raise HTTPException(status_code=500, detail="Database imefeli")
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        if payload.get("role") not in ["admin", "buyer"]:
            raise HTTPException(status_code=403, detail="Hauna ruhusa.")
    except JWTError:
        raise HTTPException(status_code=401, detail="Token si sahihi au imeisha muda")
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM processed_products WHERE product_id = %s", (product_id,))
    product = cursor.fetchone()
    cursor.close()
    conn.close()
    if not product:
        raise HTTPException(status_code=404, detail="Bidhaa haipatikani")
    trace_url = f"http://127.0.0.1:8000/trace/{product['batch_number']}"
    qr = qrcode.QRCode(version=1, box_size=10, border=5)
    qr.add_data(trace_url)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    file_path = f"uploads/qr_{product_id}.png"
    img.save(file_path)
    return FileResponse(file_path, media_type="image/png")

# API ZA KUFUATILIA BIDHAA (PRODUCT TRACEABILITY)
@app.get("/trace/{batch_number}")
def trace_product(batch_number: str):
    conn = get_db_connection()
    if not conn:
        raise HTTPException(status_code=500, detail="Database imefeli")
    cursor = conn.cursor(dictionary=True)
    sql = """SELECT p.*, fg.group_name, fg.district, fg.ward FROM processed_products p JOIN farmer_groups fg ON p.group_id = fg.group_id WHERE p.batch_number = %s"""
    cursor.execute(sql, (batch_number,))
    product = cursor.fetchone()
    cursor.close()
    conn.close()
    if not product:
        raise HTTPException(status_code=404, detail="Bidhaa haipatikani")
    return {
        "product_name": product['product_name'],
        "raw_material": product['raw_material'],
        "quantity_produced": product['quantity_produced'],
        "production_date": product['production_date'],
        "batch_number": product['batch_number'],
        "group_name": product['group_name'],
        "district": product['district'],
        "ward": product['ward']
    }


# API ZA ODA (ORDERS)
@app.post("/orders/create")
def create_order(order: OrderCreate, token: str = Depends(oauth2_scheme)):
    conn = get_db_connection()
    if not conn:
        raise HTTPException(status_code=500, detail="Database imefeli")
    cursor = conn.cursor(dictionary=True)
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        if payload.get("role") not in ["buyer", "admin"]:
            raise HTTPException(status_code=403, detail="Hauna ruhusa. Ni Mnunuzi pekee.")
    except JWTError:
        raise HTTPException(status_code=401, detail="Token si sahihi au imeisha muda")
    
    cursor.execute("SELECT * FROM processed_products WHERE product_id = %s", (order.product_id,))
    product = cursor.fetchone()
    if not product:
        raise HTTPException(status_code=404, detail="Bidhaa haipatikani")
    
    # Tafuta bei ya soko kwa raw_material ya bidhaa
    cursor.execute("SELECT price_per_kg FROM market_prices WHERE crop_type = %s ORDER BY updated_at DESC LIMIT 1", (product['raw_material'],))
    price_row = cursor.fetchone()
    
    if price_row:
        price_per_kg = price_row['price_per_kg']
    else:
        price_per_kg = 1000  # Bei ya mfano kama hakuna bei kwenye database
    
    total_price = order.quantity *float(price_per_kg) 
    
    sql = """INSERT INTO orders (buyer_id, product_id, quantity, total_price) VALUES (%s, %s, %s, %s)"""
    values = (order.buyer_id, order.product_id, order.quantity, total_price)
    try:
        cursor.execute(sql, values)
        conn.commit()
        return {"message": "Oda imewekwa kwa mafanikio!", "order_id": cursor.lastrowid, "total_price": total_price}
    except mysql.connector.Error as err:
        conn.rollback()
        raise HTTPException(status_code=400, detail=f"Hitilafu: {err}")
    finally:
        cursor.close()
        conn.close()
        
# API ZA ODA (ORDERS)
@app.get("/orders")
def get_orders(token: str = Depends(oauth2_scheme)):
    conn = get_db_connection()
    if not conn:
        raise HTTPException(status_code=500, detail="Database imefeli")
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        if payload.get("role") not in ["admin", "buyer"]:
            raise HTTPException(status_code=403, detail="Hauna ruhusa.")
    except JWTError:
        raise HTTPException(status_code=401, detail="Token si sahihi au imeisha muda")
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM orders")
    orders = cursor.fetchall()
    cursor.close()
    conn.close()
    return orders


@app.post("/orders/{order_id}/pay")
def pay_order(order_id: int, token: str = Depends(oauth2_scheme)):
    conn = get_db_connection()
    if not conn:
        raise HTTPException(status_code=500, detail="Database imefeli")
    cursor = conn.cursor(dictionary=True)
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        if payload.get("role") not in ["buyer", "admin"]:
            raise HTTPException(status_code=403, detail="Hauna ruhusa.")
    except JWTError:
        raise HTTPException(status_code=401, detail="Token si sahihi au imeisha muda")
    cursor.execute("SELECT * FROM orders WHERE order_id = %s", (order_id,))
    order = cursor.fetchone()
    if not order:
        raise HTTPException(status_code=404, detail="Oda haipatikani")
    if order['escrow_status'] != 'unpaid':
        raise HTTPException(status_code=400, detail="Oda hii tayari imelipiwa")
    cursor.execute("UPDATE orders SET escrow_status = 'paid', status = 'confirmed' WHERE order_id = %s", (order_id,))
    conn.commit()
    cursor.close()
    conn.close()
    return {"message": "Malipo yamewekwa kwenye Escrow!", "amount": order['total_price']}

@app.post("/orders/{order_id}/confirm")
def confirm_order(order_id: int, token: str = Depends(oauth2_scheme)):
    conn = get_db_connection()
    if not conn:
        raise HTTPException(status_code=500, detail="Database imefeli")
    cursor = conn.cursor(dictionary=True)
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        if payload.get("role") not in ["admin"]:
            raise HTTPException(status_code=403, detail="Hauna ruhusa. Ni Admin pekee.")
    except JWTError:
        raise HTTPException(status_code=401, detail="Token si sahihi au imeisha muda")
    cursor.execute("SELECT * FROM orders WHERE order_id = %s", (order_id,))
    order = cursor.fetchone()
    if not order:
        raise HTTPException(status_code=404, detail="Oda haipatikani")
    if order['escrow_status'] != 'paid':
        raise HTTPException(status_code=400, detail="Malipo hayajawekwa kwenye Escrow")
    cursor.execute("UPDATE orders SET escrow_status = 'released', status = 'delivered' WHERE order_id = %s", (order_id,))
    conn.commit()
    
    # Tuma taarifa kwa mkulima (kwa mfano, user_id = 1)
    send_notification_to_user(order['buyer_id'], f"Oda yako #{order_id} imethibitishwa na pesa imetolewa kwa kikundi.")
    cursor.close()
    conn.close()
    return {"message": "Oda imethibitishwa na pesa imetolewa kwa kikundi!", "amount": order['total_price']}

# API ZA STATS
@app.get("/stats")
def get_stats(token: str = Depends(oauth2_scheme)):
    conn = get_db_connection()
    if not conn:
        raise HTTPException(status_code=500, detail="Database imefeli")
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        if payload.get("role") not in ["admin","buyer", "extension_officer"]:
            raise HTTPException(status_code=403, detail="Hauna ruhusa. Ni Admin pekee.")
    except JWTError:
        raise HTTPException(status_code=401, detail="Token si sahihi au imeisha muda")
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT COUNT(*) as total FROM users")
    users_count = cursor.fetchone()['total']
    cursor.execute("SELECT COUNT(*) as total FROM farmer_groups")
    groups_count = cursor.fetchone()['total']
    cursor.execute("SELECT COUNT(*) as total FROM harvests")
    harvests_count = cursor.fetchone()['total']
    cursor.execute("SELECT COUNT(*) as total FROM processed_products")
    products_count = cursor.fetchone()['total']
    cursor.close()
    conn.close()
    return {"users": users_count, "groups": groups_count, "harvests": harvests_count, "products": products_count}

# API YA USSD 
@app.post("/ussd")
async def ussd_callback(phoneNumber: str = Query("0755555555"), text: str = Query("")):
    inputs = text.split("*") if text else []
    
    # MENU KUU
    if text == "":
        response = "CON Karibu Kilimo Biashara\n"
        response += "1. Angalia Bei\n"
        response += "2. Sajili Mavuno\n"
        response += "3. Hali ya Malipo\n"
        response += "4. Vikundi Vyangu\n"
        response += "5. Agiza Bidhaa\n"
        response += "6. Jisajili (Mkulima Mpya)\n"
        return PlainTextResponse(response)
    
    # CHAGUO 1: ANGALIA BEI
    elif inputs[0] == "1":
        conn = get_db_connection()
        if conn:
            cursor = conn.cursor(dictionary=True)
            cursor.execute("SELECT crop_type, price_per_kg FROM market_prices ORDER BY crop_type")
            prices = cursor.fetchall()
            cursor.close()
            conn.close()
            if prices:
                response = "END Bei za soko:\n"
                for p in prices:
                    response += f"{p['crop_type']}: TZS {p['price_per_kg']}/kg\n"
                return PlainTextResponse(response)
        return PlainTextResponse("END Bei hazipatikani kwa sasa.")
    
    # CHAGUO 2: SAJILI MAVUNO
    elif inputs[0] == "2":
        if len(inputs) == 1:
            return PlainTextResponse("CON Weka aina ya zao:\n1. Alizeti\n2. Mahindi")
        elif len(inputs) == 2:
            return PlainTextResponse("CON Weka kiasi kwa kilo:")
        elif len(inputs) == 3:
            conn = get_db_connection()
            if conn:
                cursor = conn.cursor(dictionary=True)
                cursor.execute("SELECT user_id FROM users WHERE phone_number = %s", (phoneNumber,))
                user = cursor.fetchone()
                if not user:
                    return PlainTextResponse("END Namba yako haijasajiliwa.")
                cursor.execute("SELECT group_id FROM group_members WHERE user_id = %s", (user['user_id'],))
                group = cursor.fetchone()
                if not group:
                    return PlainTextResponse("END Hujaungwa kwenye kikundi chochote.")
                crop = "Alizeti" if inputs[1] == "1" else "Mahindi"
                quantity = float(inputs[2])
                sql = "INSERT INTO harvests (group_id, crop_type, quantity_kg, quality_grade, harvest_date) VALUES (%s, %s, %s, 'A', CURDATE())"
                cursor.execute(sql, (group['group_id'], crop, quantity))
                conn.commit()
                cursor.close()
                conn.close()
                return PlainTextResponse(f"END Mavuno yamesajiliwa!\nZao: {crop}\nKiasi: {quantity} kg")
            return PlainTextResponse("END Hitilafu: Database imefeli")
    
    # CHAGUO 3: HALI YA MALIPO
    elif inputs[0] == "3":
        conn = get_db_connection()
        if conn:
            cursor = conn.cursor(dictionary=True)
            cursor.execute("SELECT user_id FROM users WHERE phone_number = %s", (phoneNumber,))
            user = cursor.fetchone()
            if not user:
                return PlainTextResponse("END Namba yako haijasajiliwa.")
            cursor.execute("SELECT group_id FROM group_members WHERE user_id = %s", (user['user_id'],))
            group = cursor.fetchone()
            if not group:
                return PlainTextResponse("END Hujaungwa kwenye kikundi chochote.")
            cursor.execute("SELECT c.contract_id, c.crop_type, c.total_amount, c.status FROM contracts c WHERE c.group_id = %s ORDER BY c.created_at DESC LIMIT 3", (group['group_id'],))
            contracts = cursor.fetchall()
            cursor.close()
            conn.close()
            if not contracts:
                return PlainTextResponse("END Hakuna mikataba yoyote kwa kikundi chako.")
            response = "END Hali ya mikataba yako:\n"
            for c in contracts:
                response += f"Mkataba #{c['contract_id']}: {c['crop_type']} - TZS {c['total_amount']} ({c['status']})\n"
            return PlainTextResponse(response)
    
    # CHAGUO 4: VIKUNDI VYANGU
    elif inputs[0] == "4":
        conn = get_db_connection()
        if conn:
            cursor = conn.cursor(dictionary=True)
            cursor.execute("SELECT user_id FROM users WHERE phone_number = %s", (phoneNumber,))
            user = cursor.fetchone()
            if not user:
                return PlainTextResponse("END Namba yako haijasajiliwa.")
            cursor.execute("SELECT fg.group_id, fg.group_name, fg.district FROM group_members gm JOIN farmer_groups fg ON gm.group_id = fg.group_id WHERE gm.user_id = %s", (user['user_id'],))
            groups = cursor.fetchall()
            cursor.close()
            conn.close()
            if not groups:
                return PlainTextResponse("END Hujaungwa kwenye kikundi chochote.")
            response = "END Vikundi vyako:\n"
            for g in groups:
                response += f"#{g['group_id']}: {g['group_name']} ({g['district']})\n"
            return PlainTextResponse(response)
    
    # CHAGUO 5: AGIZA BIDHAA
    elif inputs[0] == "5":
        if len(inputs) == 1:
            return PlainTextResponse("CON Weka Product ID:")
        elif len(inputs) == 2:
            return PlainTextResponse("CON Weka Kiasi (kg):")
        elif len(inputs) == 3:
            conn = get_db_connection()
            if conn:
                cursor = conn.cursor(dictionary=True)
                cursor.execute("SELECT user_id FROM users WHERE phone_number = %s", (phoneNumber,))
                user = cursor.fetchone()
                if not user:
                    return PlainTextResponse("END Namba yako haijasajiliwa.")
                product_id = int(inputs[1])
                quantity = float(inputs[2])
                cursor.execute("SELECT * FROM processed_products WHERE product_id = %s", (product_id,))
                product = cursor.fetchone()
                if not product:
                    return PlainTextResponse("END Bidhaa haipatikani.")
                cursor.execute("SELECT price_per_kg FROM market_prices WHERE crop_type = %s ORDER BY updated_at DESC LIMIT 1", (product['raw_material'],))
                price_row = cursor.fetchone()
                price_per_kg = float(price_row['price_per_kg']) if price_row else 1000.0
                total_price = quantity * price_per_kg
                sql = "INSERT INTO orders (buyer_id, product_id, quantity, total_price) VALUES (%s, %s, %s, %s)"
                cursor.execute(sql, (user['user_id'], product_id, quantity, total_price))
                conn.commit()
                cursor.close()
                conn.close()
                return PlainTextResponse(f"END Oda imewekwa!\nBidhaa: {product['product_name']}\nKiasi: {quantity} kg\nJumla: TZS {total_price}")
            return PlainTextResponse("END Hitilafu: Database imefeli")
    
    # CHAGUO 6: JISAJILI (MKULIMA MPYA)
    elif inputs[0] == "6":
        if len(inputs) == 1:
            return PlainTextResponse("CON Weka Jina lako la kwanza:")
        elif len(inputs) == 2:
            return PlainTextResponse("CON Weka Jina lako la mwisho:")
        elif len(inputs) == 3:
            return PlainTextResponse("CON Weka Namba ya NIDA:")
        elif len(inputs) == 4:
            return PlainTextResponse("CON Weka Neno la Siri (password):")
        elif len(inputs) == 5:
            conn = get_db_connection()
            if conn:
                cursor = conn.cursor(dictionary=True)
                first_name = inputs[1]
                last_name = inputs[2]
                nida_number = inputs[3]
                password = inputs[4]
                
                # Angalia kama namba ya simu tayari ipo
                cursor.execute("SELECT * FROM users WHERE phone_number = %s", (phoneNumber,))
                existing = cursor.fetchone()
                if existing:
                    return PlainTextResponse("END Namba hii tayari imesajiliwa.")
                
                hashed_password = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
                
                sql = """INSERT INTO users (nida_number, first_name, last_name, phone_number, role, password_hash, location_ward, location_district) 
                         VALUES (%s, %s, %s, %s, 'farmer', %s, 'Unknown', 'Unknown')"""
                try:
                    cursor.execute(sql, (nida_number, first_name, last_name, phoneNumber, hashed_password))
                    conn.commit()
                    return PlainTextResponse(f"END Hongera {first_name}!\nUmejisajili kama Mkulima.\nTumia namba yako kuingia.")
                except mysql.connector.Error as err:
                    conn.rollback()
                    return PlainTextResponse(f"END Hitilafu: {err}")
                finally:
                    cursor.close()
                    conn.close()
            return PlainTextResponse("END Hitilafu: Database imefeli")
    
    # CHAGUO LISILO SAHIHI
    else:
        return PlainTextResponse("END Chaguo si sahihi. Jaribu tena.")
    
    
    # Muundo wa data ya Taarifa
class NotificationCreate(BaseModel):
    user_id: int
    message: str

# API ya Kutuma Taarifa (SMS Mock)
@app.post("/notifications/send")
def send_notification(notif: NotificationCreate, token: str = Depends(oauth2_scheme)):
    conn = get_db_connection()
    if not conn:
        raise HTTPException(status_code=500, detail="Database imefeli")
    cursor = conn.cursor(dictionary=True)
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        if payload.get("role") not in ["admin"]:
            raise HTTPException(status_code=403, detail="Ni Admin pekee.")
    except JWTError:
        raise HTTPException(status_code=401, detail="Token si sahihi.")
    sql = "INSERT INTO notifications (user_id, message) VALUES (%s, %s)"
    try:
        cursor.execute(sql, (notif.user_id, notif.message))
        conn.commit()
        return {"message": "Taarifa imewekwa kwenye foleni (queue)!", "notification_id": cursor.lastrowid}
    except mysql.connector.Error as err:
        conn.rollback()
        raise HTTPException(status_code=400, detail=f"Hitilafu: {err}")
    finally:
        cursor.close()
        conn.close()

# API ya Kuona Taarifa za Mtumiaji
@app.get("/notifications/{user_id}")
def get_notifications(user_id: int, token: str = Depends(oauth2_scheme)):
    conn = get_db_connection()
    if not conn:
        raise HTTPException(status_code=500, detail="Database imefeli")
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        if payload.get("role") not in ["admin", "farmer"]:
            raise HTTPException(status_code=403, detail="Hauna ruhusa.")
    except JWTError:
        raise HTTPException(status_code=401, detail="Token si sahihi.")
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM notifications WHERE user_id = %s ORDER BY created_at DESC", (user_id,))
    notifs = cursor.fetchall()
    cursor.close()
    conn.close()
    return notifs

# API ZA SHAMBANI (FARMS)
@app.get("/farms")
def get_farms(token: str = Depends(oauth2_scheme)):
    conn = get_db_connection()
    if not conn:
        raise HTTPException(status_code=500, detail="Database imefeli")
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        if payload.get("role") not in ["admin", "extension_officer"]:
            raise HTTPException(status_code=403, detail="Hauna ruhusa.")
    except JWTError:
        raise HTTPException(status_code=401, detail="Token si sahihi au imeisha muda")
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM farms")
    farms = cursor.fetchall()
    cursor.close()
    conn.close()
    return farms

# API ZA UKAGUZI WA SHAMBANI (FARM INSPECTIONS)
@app.get("/farms/{farm_id}/inspections")
def get_farm_inspections(farm_id: int, token: str = Depends(oauth2_scheme)):
    conn = get_db_connection()
    if not conn:
        raise HTTPException(status_code=500, detail="Database imefeli")
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        if payload.get("role") not in ["admin", "extension_officer"]:
            raise HTTPException(status_code=403, detail="Hauna ruhusa.")
    except JWTError:
        raise HTTPException(status_code=401, detail="Token si sahihi au imeisha muda")
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM farm_inspections WHERE farm_id = %s", (farm_id,))
    inspections = cursor.fetchall()
    cursor.close()
    conn.close()
    return inspections


# Muundo wa data ya Mkopo wa Pembejeo
class InputLoanApply(BaseModel):
    group_id: int
    input_type: str
    quantity: float
    unit: str = "kg"
    total_cost: float

# API ya Kuomba Mkopo wa Pembejeo
@app.post("/input-loans/apply")
def apply_input_loan(loan: InputLoanApply, token: str = Depends(oauth2_scheme)):
    conn = get_db_connection()
    if not conn:
        raise HTTPException(status_code=500, detail="Database imefeli")
    cursor = conn.cursor(dictionary=True)
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        if payload.get("role") not in ["admin", "extension_officer", "farmer"]:
            raise HTTPException(status_code=403, detail="Hauna ruhusa.")
    except JWTError:
        raise HTTPException(status_code=401, detail="Token si sahihi au imeisha muda")
    cursor.execute("SELECT * FROM farmer_groups WHERE group_id = %s", (loan.group_id,))
    group = cursor.fetchone()
    if not group:
        raise HTTPException(status_code=404, detail="Kikundi hakijapatikana")
    sql = """INSERT INTO input_loans (group_id, input_type, quantity, unit, total_cost) VALUES (%s, %s, %s, %s, %s)"""
    values = (loan.group_id, loan.input_type, loan.quantity, loan.unit, loan.total_cost)
    try:
        cursor.execute(sql, values)
        conn.commit()
        return {"message": "Ombi la pembejeo limewasilishwa!", "input_loan_id": cursor.lastrowid}
    except mysql.connector.Error as err:
        conn.rollback()
        raise HTTPException(status_code=400, detail=f"Hitilafu: {err}")
    finally:
        cursor.close()
        conn.close()

# API ya Kuonyesha Mikopo ya Pembejeo
@app.get("/input-loans")
def get_input_loans(token: str = Depends(oauth2_scheme)):
    conn = get_db_connection()
    if not conn:
        raise HTTPException(status_code=500, detail="Database imefeli")
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        if payload.get("role") not in ["admin", "farmer", "extension_officer"]:
            raise HTTPException(status_code=403, detail="Hauna ruhusa.")
    except JWTError:
        raise HTTPException(status_code=401, detail="Token si sahihi au imeisha muda")
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM input_loans")
    loans = cursor.fetchall()
    cursor.close()
    conn.close()
    return loans

# API ya Kurejesha Mkopo wa Pembejeo (Admin pekee)
@app.put("/input-loans/{input_loan_id}/repay")
def repay_input_loan(input_loan_id: int, token: str = Depends(oauth2_scheme)):
    conn = get_db_connection()
    if not conn:
        raise HTTPException(status_code=500, detail="Database imefeli")
    cursor = conn.cursor(dictionary=True)
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        if payload.get("role") != "admin":
            raise HTTPException(status_code=403, detail="Ni Admin pekee.")
    except JWTError:
        raise HTTPException(status_code=401, detail="Token si sahihi.")
    cursor.execute("SELECT * FROM input_loans WHERE input_loan_id = %s", (input_loan_id,))
    loan = cursor.fetchone()
    if not loan:
        raise HTTPException(status_code=404, detail="Mkopo wa pembejeo haupatikani.")
    if loan['status'] != 'approved':
        raise HTTPException(status_code=400, detail="Mkopo haujaIdhinishwa au umeshalipwa.")
    cursor.execute("UPDATE input_loans SET status = 'repaid' WHERE input_loan_id = %s", (input_loan_id,))
    conn.commit()
    cursor.close()
    conn.close()
    return {"message": "Mkopo wa pembejeo umewekwa alama kuwa umelipwa!"}


# API ya Ripoti ya Mavuno
@app.get("/reports/harvests")
def report_harvests(token: str = Depends(oauth2_scheme)):
    conn = get_db_connection()
    if not conn:
        raise HTTPException(status_code=500, detail="Database imefeli")
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        if payload.get("role") not in ["admin"]:
            raise HTTPException(status_code=403, detail="Ni Admin pekee.")
    except JWTError:
        raise HTTPException(status_code=401, detail="Token si sahihi.")
    cursor = conn.cursor(dictionary=True)
    sql = """SELECT h.harvest_id, h.group_id, fg.group_name, h.crop_type, h.quantity_kg, h.quality_grade, h.harvest_date 
             FROM harvests h 
             JOIN farmer_groups fg ON h.group_id = fg.group_id 
             ORDER BY h.harvest_date DESC"""
    cursor.execute(sql)
    harvests = cursor.fetchall()
    cursor.close()
    conn.close()
    return {"report": "Harvests", "total_records": len(harvests), "data": harvests}

# API ya Ripoti ya Mikopo
@app.get("/reports/loans")
def report_loans(token: str = Depends(oauth2_scheme)):
    conn = get_db_connection()
    if not conn:
        raise HTTPException(status_code=500, detail="Database imefeli")
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        if payload.get("role") not in ["admin"]:
            raise HTTPException(status_code=403, detail="Ni Admin pekee.")
    except JWTError:
        raise HTTPException(status_code=401, detail="Token si sahihi.")
    cursor = conn.cursor(dictionary=True)
    sql = """SELECT l.loan_id, l.group_id, fg.group_name, l.amount, l.interest_rate, l.duration_months, l.status, l.applied_at 
             FROM loans l 
             JOIN farmer_groups fg ON l.group_id = fg.group_id 
             ORDER BY l.applied_at DESC"""
    cursor.execute(sql)
    loans = cursor.fetchall()
    cursor.close()
    conn.close()
    return {"report": "Loans", "total_records": len(loans), "data": loans}

# API ya Ripoti ya Escrow
@app.get("/reports/escrow")
def report_escrow(token: str = Depends(oauth2_scheme)):
    conn = get_db_connection()
    if not conn:
        raise HTTPException(status_code=500, detail="Database imefeli")
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        if payload.get("role") not in ["admin"]:
            raise HTTPException(status_code=403, detail="Ni Admin pekee.")
    except JWTError:
        raise HTTPException(status_code=401, detail="Token si sahihi.")
    cursor = conn.cursor(dictionary=True)
    sql = """SELECT t.transaction_id, t.contract_id, c.crop_type, t.amount, t.transaction_type, t.status, t.created_at 
             FROM escrow_transactions t 
             JOIN contracts c ON t.contract_id = c.contract_id 
             ORDER BY t.created_at DESC"""
    cursor.execute(sql)
    transactions = cursor.fetchall()
    cursor.close()
    conn.close()
    return {"report": "Escrow Transactions", "total_records": len(transactions), "data": transactions}

# API ya Ripoti ya Bidhaa
@app.get("/reports/products")
def report_products(token: str = Depends(oauth2_scheme)):
    conn = get_db_connection()
    if not conn:
        raise HTTPException(status_code=500, detail="Database imefeli")
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        if payload.get("role") not in ["admin"]:
            raise HTTPException(status_code=403, detail="Ni Admin pekee.")
    except JWTError:
        raise HTTPException(status_code=401, detail="Token si sahihi.")
    cursor = conn.cursor(dictionary=True)
    sql = """SELECT p.product_id, p.group_id, fg.group_name, p.product_name, p.raw_material, p.quantity_produced, p.unit, p.production_date 
             FROM processed_products p 
             JOIN farmer_groups fg ON p.group_id = fg.group_id 
             ORDER BY p.production_date DESC"""
    cursor.execute(sql)
    products = cursor.fetchall()
    cursor.close()
    conn.close()
    return {"report": "Processed Products", "total_records": len(products), "data": products}

# API ya Ripoti ya Vikundi
@app.get("/reports/groups")
def report_groups(token: str = Depends(oauth2_scheme)):
    conn = get_db_connection()
    if not conn:
        raise HTTPException(status_code=500, detail="Database imefeli")
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        if payload.get("role") not in ["admin"]:
            raise HTTPException(status_code=403, detail="Ni Admin pekee.")
    except JWTError:
        raise HTTPException(status_code=401, detail="Token si sahihi.")
    cursor = conn.cursor(dictionary=True)
    sql = """SELECT fg.group_id, fg.group_name, fg.district, fg.ward,
             (SELECT COUNT(*) FROM group_members gm WHERE gm.group_id = fg.group_id) as members_count,
             (SELECT COUNT(*) FROM harvests h WHERE h.group_id = fg.group_id) as harvests_count,
             (SELECT COUNT(*) FROM loans l WHERE l.group_id = fg.group_id) as loans_count
             FROM farmer_groups fg
             ORDER BY fg.group_id"""
    cursor.execute(sql)
    groups = cursor.fetchall()
    cursor.close()
    conn.close()
    return {"report": "Groups Summary", "total_records": len(groups), "data": groups}

# Muundo wa data ya Bei
class PriceSet(BaseModel):
    crop_type: str
    price_per_kg: float
    market_location: str = "Kilombero"

# API ya Kuweka Bei (Admin pekee)
@app.post("/prices/set")
def set_price(price: PriceSet, token: str = Depends(oauth2_scheme)):
    conn = get_db_connection()
    if not conn:
        raise HTTPException(status_code=500, detail="Database imefeli")
    cursor = conn.cursor(dictionary=True)
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        if payload.get("role") not in ["admin"]:
            raise HTTPException(status_code=403, detail="Ni Admin pekee.")
    except JWTError:
        raise HTTPException(status_code=401, detail="Token si sahihi.")
    sql = """INSERT INTO market_prices (crop_type, price_per_kg, market_location) 
             VALUES (%s, %s, %s)"""
    values = (price.crop_type, price.price_per_kg, price.market_location)
    try:
        cursor.execute(sql, values)
        conn.commit()
        return {"message": "Bei imewekwa kwa mafanikio!", "price_id": cursor.lastrowid}
    except mysql.connector.Error as err:
        conn.rollback()
        raise HTTPException(status_code=400, detail=f"Hitilafu: {err}")
    finally:
        cursor.close()
        conn.close()

# API ya Kuonyesha Bei (Wote)
@app.get("/prices")
def get_prices():
    conn = get_db_connection()
    if not conn:
        raise HTTPException(status_code=500, detail="Database imefeli")
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM market_prices ORDER BY updated_at DESC")
    prices = cursor.fetchall()
    cursor.close()
    conn.close()
    return prices


# Muundo wa data ya Ujumbe
class MessageCreate(BaseModel):
    receiver_id: int
    subject: str
    body: str

# API ya Kutuma Ujumbe
@app.post("/messages/send")
def send_message(msg: MessageCreate, token: str = Depends(oauth2_scheme)):
    conn = get_db_connection()
    if not conn:
        raise HTTPException(status_code=500, detail="Database imefeli")
    cursor = conn.cursor(dictionary=True)
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        sender_phone = payload.get("sub")
    except JWTError:
        raise HTTPException(status_code=401, detail="Token si sahihi.")
    
    # Pata sender_id kutoka phone_number
    cursor.execute("SELECT user_id FROM users WHERE phone_number = %s", (sender_phone,))
    sender = cursor.fetchone()
    if not sender:
        raise HTTPException(status_code=404, detail="Mtumiaji hajapatikana.")
    
    sql = """INSERT INTO messages (sender_id, receiver_id, subject, body) VALUES (%s, %s, %s, %s)"""
    values = (sender['user_id'], msg.receiver_id, msg.subject, msg.body)
    try:
        cursor.execute(sql, values)
        conn.commit()
        return {"message": "Ujumbe umetumwa!", "message_id": cursor.lastrowid}
    except mysql.connector.Error as err:
        conn.rollback()
        raise HTTPException(status_code=400, detail=f"Hitilafu: {err}")
    finally:
        cursor.close()
        conn.close()

# API ya Kuonyesha Ujumbe (kwa mtumiaji aliyeingia)
@app.get("/messages")
def get_messages(token: str = Depends(oauth2_scheme)):
    conn = get_db_connection()
    if not conn:
        raise HTTPException(status_code=500, detail="Database imefeli")
    cursor = conn.cursor(dictionary=True)
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        phone = payload.get("sub")
    except JWTError:
        raise HTTPException(status_code=401, detail="Token si sahihi.")
    
    cursor.execute("SELECT user_id FROM users WHERE phone_number = %s", (phone,))
    user = cursor.fetchone()
    if not user:
        raise HTTPException(status_code=404, detail="Mtumiaji hajapatikana.")
    
    cursor.execute("SELECT * FROM messages WHERE receiver_id = %s ORDER BY created_at DESC", (user['user_id'],))
    messages = cursor.fetchall()
    cursor.close()
    conn.close()
    return messages