import string
import secrets
import redis
import os
from fastapi import FastAPI, HTTPException, Depends, BackgroundTasks
from fastapi.responses import RedirectResponse, HTMLResponse # <--- Added HTMLResponse
from sqlalchemy.orm import Session
from . import models, schemas, database

app = FastAPI()

# 1. Create Database Tables on Startup
models.Base.metadata.create_all(bind=database.engine)

# 2. Connect to Redis (The Cache)
# We get REDIS_URL from docker-compose.yml
redis_client = redis.Redis.from_url(os.getenv("REDIS_URL"), decode_responses=True)

def generate_short_code(length=6):
    """Generate a random 6-character string (e.g., 'Ax7s91')"""
    chars = string.ascii_letters + string.digits
    return ''.join(secrets.choice(chars) for _ in range(length))

def update_click_stats(db: Session, short_code: str, user_agent: str):
    """
    Background Task: Updates DB click count.
    This runs AFTER the response is sent to the user to keep the API fast.
    """
    db_url = db.query(models.URLItem).filter(models.URLItem.short_code == short_code).first()
    if db_url:
        db_url.click_count += 1
        db.commit()
        print(f"Stats updated for {short_code}. Agent: {user_agent}")

@app.get("/", response_class=HTMLResponse)
def read_root():
    # This reads the HTML file we just created and sends it to the browser
    with open("app/index.html", "r") as f:
        return f.read()

@app.post("/shorten", response_model=schemas.URLResponse)
def shorten_url(item: schemas.URLCreate, db: Session = Depends(database.get_db)):
    # 1. Check if the URL already exists in the Database
    # We query the DB to see if 'original_url' matches the input
    existing_url = db.query(models.URLItem).filter(models.URLItem.original_url == item.url).first()

    if existing_url:
        print(f"URL already exists: {existing_url.short_code}")
        
        # Ensure it is in Redis (In case the cache expired, we put it back)
        redis_client.set(existing_url.short_code, item.url, ex=86400)
        
        # Return the existing code immediately
        return {"short_code": existing_url.short_code, "original_url": item.url}

    # --- If NOT found, create a new one (Old Logic) ---
    
    # 2. Generate Code
    short_code = generate_short_code()
    
    # 3. Save to Database
    db_url = models.URLItem(original_url=item.url, short_code=short_code)
    db.add(db_url)
    db.commit()
    db.refresh(db_url)
    
    # 4. Save to Redis
    redis_client.set(short_code, item.url, ex=86400)
    
    return {"short_code": short_code, "original_url": item.url}

@app.get("/{short_code}")
def redirect_to_url(
    short_code: str, 
    background_tasks: BackgroundTasks,
    user_agent: str | None = None, # Captures the browser info automatically
    db: Session = Depends(database.get_db)
):
    # D. Check Redis First (Cache Hit)
    cache_url = redis_client.get(short_code)
    
    if cache_url:
        print(f"CACHE HIT: {short_code}")
        original_url = cache_url
    else:
        # E. Check Database (Cache Miss)
        print(f"CACHE MISS: {short_code}")
        db_url = db.query(models.URLItem).filter(models.URLItem.short_code == short_code).first()
        if db_url is None:
            raise HTTPException(status_code=404, detail="URL not found")
        
        original_url = db_url.original_url
        # F. Populate Cache for next time
        redis_client.set(short_code, original_url, ex=86400)

    # G. Add Analytics to Background Task
    # The user gets redirected immediately; the DB update happens separately.
    background_tasks.add_task(update_click_stats, db, short_code, user_agent or "Unknown")

    return RedirectResponse(url=original_url)

@app.get("/stats/{short_code}")
def get_stats(short_code: str, db: Session = Depends(database.get_db)):
    db_url = db.query(models.URLItem).filter(models.URLItem.short_code == short_code).first()
    if not db_url:
        raise HTTPException(status_code=404, detail="URL not found")
    return {"short_code": short_code, "clicks": db_url.click_count}

