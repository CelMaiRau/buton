import os
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from devices import router as devices_router
from users import USERS

app = FastAPI()

# --- Fix static path ---
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATIC_DIR = os.path.join(BASE_DIR, "static")
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

# --- Include router ---
app.include_router(devices_router, prefix="/api")

# --- Login simplu ---
@app.post("/api/login")
async def login(request: Request):
    data = await request.json()
    username = data.get("username")
    password = data.get("password")
    user = USERS.get(username)
    if not user or user["password"] != password:
        raise HTTPException(status_code=401, detail="Username sau parola incorecta")
    response = {"role": user["role"]}
    return response

@app.post("/api/logout")
async def logout():
    return {"detail": "Delogat"}

@app.get("/")
async def root():
    return RedirectResponse(url="/static/index.html")
