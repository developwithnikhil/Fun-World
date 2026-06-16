import uvicorn
import os

if __name__ == "__main__":
    # Ensure working directory is the root directory
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    print("Starting Fun World FastAPI server at http://127.0.0.1:8000")
    uvicorn.run("backend.main:app", host="127.0.0.1", port=8000, reload=True)
