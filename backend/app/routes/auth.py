from fastapi import APIRouter, HTTPException, status, Depends
from app.schemas.auth import UserRegister, UserLogin, TokenResponse, UserResponse
from app.utils.security import hash_password, verify_password
from app.utils.auth import create_access_token, get_current_user
from app.database.mongodb import get_users_collection
from app.models.user import create_user_document

router = APIRouter()

@router.post("/register", response_model=UserResponse)
async def register(user_data: UserRegister):
    if user_data.password != user_data.confirm_password:
        raise HTTPException(status_code=400, detail="Passwords do not match")
    
    users_col = get_users_collection()
    existing_user = await users_col.find_one({"email": user_data.email})
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    hashed_pw = hash_password(user_data.password)
    user_doc = create_user_document(user_data.full_name, user_data.email, hashed_pw)
    result = await users_col.insert_one(user_doc)
    
    user_doc['id'] = str(result.inserted_id)
    return user_doc

@router.post("/login", response_model=TokenResponse)
async def login(user_data: UserLogin):
    users_col = get_users_collection()
    user = await users_col.find_one({"email": user_data.email})
    
    if not user or not verify_password(user_data.password, user['password_hash']):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password")
    
    access_token = create_access_token(data={"sub": user["email"]})
    return {"access_token": access_token, "token_type": "bearer"}

@router.get("/me", response_model=UserResponse)
async def get_me(current_user: dict = Depends(get_current_user)):
    current_user['id'] = str(current_user['_id'])
    return current_user
