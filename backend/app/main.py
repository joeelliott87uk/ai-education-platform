from fastapi import FastAPI

app = FastAPI(title="AI Workshop")

@app.get("/")
def root():
    return {"status": "ok"}
