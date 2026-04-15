from typing import List, Optional
from datetime import datetime, timedelta
from enum import Enum

from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from pydantic import BaseModel
from starlette.middleware.cors import CORSMiddleware
from jose import JWTError, jwt
from passlib.context import CryptContext

SECRET_KEY = "your-secret-key-keep-it-safe-in-production"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/token")

app = FastAPI()

origins = [
    "http://localhost:8080",
    "http://localhost:8081",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class Role(str, Enum):
    ADMIN = "admin"
    USER = "user"
    GUEST = "guest"


class User(BaseModel):
    username: str
    email: Optional[str] = None
    full_name: Optional[str] = None
    disabled: Optional[bool] = None
    role: Role = Role.USER


class UserInDB(User):
    hashed_password: str


class Token(BaseModel):
    access_token: str
    token_type: str
    user: User


class TokenData(BaseModel):
    username: Optional[str] = None


class UserCreate(BaseModel):
    username: str
    password: str
    email: Optional[str] = None
    full_name: Optional[str] = None


class Book(BaseModel):
    title: str
    author: str
    read: bool


BOOKS: List[Book] = []
USERS_DB: dict = {}


def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password):
    return pwd_context.hash(password)


def get_user(db, username: str):
    if username in db:
        user_dict = db[username]
        return UserInDB(**user_dict)


def authenticate_user(fake_db, username: str, password: str):
    user = get_user(fake_db, username)
    if not user:
        return False
    if not verify_password(password, user.hashed_password):
        return False
    return user


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


async def get_current_user(token: str = Depends(oauth2_scheme)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
        token_data = TokenData(username=username)
    except JWTError:
        raise credentials_exception
    user = get_user(USERS_DB, username=token_data.username)
    if user is None:
        raise credentials_exception
    return user


async def get_current_active_user(current_user: User = Depends(get_current_user)):
    if current_user.disabled:
        raise HTTPException(status_code=400, detail="Inactive user")
    return current_user


def check_role(allowed_roles: List[Role]):
    async def role_checker(current_user: User = Depends(get_current_active_user)):
        if current_user.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not enough permissions"
            )
        return current_user
    return role_checker


@app.on_event("startup")
async def startup_event():
    BOOKS.clear()
    BOOKS.append(Book(title="On the Road", author="Jack Kerouac", read=True))
    BOOKS.append(
        Book(
            title="Harry Potter and the Philosopher's Stone",
            author="J. K. Rowling",
            read=False,
        )
    )
    BOOKS.append(Book(title="Green Eggs and Ham", author="Dr. Seuss", read=True))
    
    if "admin" not in USERS_DB:
        USERS_DB["admin"] = {
            "username": "admin",
            "email": "admin@example.com",
            "full_name": "Admin User",
            "disabled": False,
            "role": Role.ADMIN,
            "hashed_password": get_password_hash("admin123")
        }
    if "user" not in USERS_DB:
        USERS_DB["user"] = {
            "username": "user",
            "email": "user@example.com",
            "full_name": "Normal User",
            "disabled": False,
            "role": Role.USER,
            "hashed_password": get_password_hash("user123")
        }


def _assert_book_id_exists(book_id: int):
    if book_id < 0 or book_id >= len(BOOKS):
        raise HTTPException(status_code=404, detail="Book not found")


class ResponseBase(BaseModel):
    status: str
    code: int
    messages: List[str] = []


class PongResponse(ResponseBase):
    data: str = "Pong!"


class BookResponse(ResponseBase):
    data: Book


class ListBooksResponse(ResponseBase):
    data: List[Book]


class UserResponse(ResponseBase):
    data: User


@app.get("/")
def index():
    return {
        "status": "ok",
        "code": 200,
        "data": "Welcome, please check /docs or /redoc",
    }


@app.get("/ping", response_model=PongResponse)
def return_pong():
    return {"status": "ok", "code": 200}


@app.post("/token", response_model=Token)
async def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends()):
    user = authenticate_user(USERS_DB, form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.username}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer", "user": user}


@app.post("/register", response_model=UserResponse)
async def register_user(user_data: UserCreate):
    if user_data.username in USERS_DB:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already registered"
        )
    
    hashed_password = get_password_hash(user_data.password)
    new_user = UserInDB(
        username=user_data.username,
        email=user_data.email,
        full_name=user_data.full_name,
        disabled=False,
        role=Role.USER,
        hashed_password=hashed_password
    )
    USERS_DB[user_data.username] = new_user.dict()
    
    return {
        "status": "success",
        "code": 201,
        "messages": ["User registered successfully"],
        "data": User(**new_user.dict())
    }


@app.get("/users/me/", response_model=User)
async def read_users_me(current_user: User = Depends(get_current_active_user)):
    return current_user


@app.get("/books", response_model=ListBooksResponse)
async def get_all_books(current_user: User = Depends(get_current_active_user)):
    return {"status": "ok", "code": 200, "data": BOOKS}


@app.post("/books", status_code=201, response_model=BookResponse)
async def create_book(
    book: Book,
    current_user: User = Depends(check_role([Role.ADMIN, Role.USER]))
):
    BOOKS.append(book)
    return {
        "status": "success",
        "code": 201,
        "messages": ["Book added !"],
        "data": book,
    }


@app.put("/books/{book_id}", response_model=BookResponse)
async def edit_book(
    book_id: int,
    book: Book,
    current_user: User = Depends(check_role([Role.ADMIN, Role.USER]))
):
    _assert_book_id_exists(book_id)
    BOOKS[book_id] = book
    return {
        "status": "success",
        "code": 200,
        "messages": ["Book edited !"],
        "data": book,
    }


@app.delete("/books/{book_id}", response_model=BookResponse)
async def remove_book(
    book_id: int,
    current_user: User = Depends(check_role([Role.ADMIN]))
):
    _assert_book_id_exists(book_id)
    removed_book = BOOKS.pop(book_id)
    return {
        "status": "success",
        "code": 200,
        "messages": ["Book removed !"],
        "data": removed_book,
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
