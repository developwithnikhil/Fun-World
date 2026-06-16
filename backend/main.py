import os
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from backend.database import init_db, save_score, get_top_scores

# Determine directory paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.dirname(BASE_DIR)

app = FastAPI(title="Fun World API", description="Backend server for Fun World game scores and leaderboards.")

# Enable CORS for developer convenience if running frontend on a separate live server
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize database on startup
@app.on_event("startup")
def startup_event():
    init_db()

# Pydantic schemas
class ScoreCreate(BaseModel):
    game: str = Field(..., description="Name of the game (e.g., 'flappy', 'guess', 'rail')")
    player: str = Field(..., min_length=1, max_length=20, description="Player name (1-20 characters)")
    score: int = Field(..., ge=0, description="Score achieved")

# API Endpoints
@app.get("/api/scores")
def get_scores(game: str = None, limit: int = 10):
    """Fetch top scores. Supports optional 'game' filter."""
    try:
        return get_top_scores(game=game, limit=limit)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/scores")
def post_score(data: ScoreCreate):
    """Save a new score."""
    try:
        save_score(data.game, data.player, data.score)
        return {"status": "success", "message": "Score saved successfully."}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Serve static folders
app.mount("/Flappy", StaticFiles(directory=os.path.join(ROOT_DIR, "Flappy"), html=True), name="flappy")
app.mount("/Guess", StaticFiles(directory=os.path.join(ROOT_DIR, "Guess"), html=True), name="guess")
app.mount("/Rail", StaticFiles(directory=os.path.join(ROOT_DIR, "Rail"), html=True), name="rail")

# Serve root assets
@app.get("/")
def read_index():
    return FileResponse(os.path.join(ROOT_DIR, "index.html"))

@app.get("/style.css")
def read_style():
    return FileResponse(os.path.join(ROOT_DIR, "style.css"))

@app.get("/script.js")
def read_script():
    return FileResponse(os.path.join(ROOT_DIR, "script.js"))
