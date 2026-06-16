import sqlite3
import os

DB_PATH = os.environ.get("DATABASE_PATH", os.path.join(os.path.dirname(__file__), "database.db"))

def get_connection():
    """Returns a connection to the SQLite database."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # Access columns by name
    return conn

def init_db():
    """Initializes the database tables."""
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS scores (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                game TEXT NOT NULL,
                player TEXT NOT NULL,
                score INTEGER NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        # Create indexes for fast sorting
        conn.execute("CREATE INDEX IF NOT EXISTS idx_scores_game_score ON scores(game, score DESC)")
        conn.commit()

def save_score(game: str, player: str, score: int):
    """Saves a new score entry."""
    with get_connection() as conn:
        conn.execute(
            "INSERT INTO scores (game, player, score) VALUES (?, ?, ?)",
            (game, player, score)
        )
        conn.commit()

def get_top_scores(game: str = None, limit: int = 10):
    """Retrieves the top high scores. Optionally filters by game."""
    query = "SELECT player, score, created_at FROM scores"
    params = []
    
    if game:
        query += " WHERE game = ?"
        params.append(game)
    
    query += " ORDER BY score DESC, created_at ASC LIMIT ?"
    params.append(limit)
    
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(query, params)
        rows = cursor.fetchall()
        
    return [dict(row) for row in rows]
