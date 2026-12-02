from fastapi import FastAPI
from app.projects import router as projects_router
from app.chat import router as chat_router
from app.academy import router as academy_router
from app.resource_routes import router as resource_router
from fastapi.staticfiles import StaticFiles
from app.image_storage import STORAGE_ROOT
from app.generation_repository import recover_interrupted_jobs
from app.resource_job_repository import recover_interrupted_resource_jobs



app = FastAPI(
    title="AI Workshop",
    version="0.1.0",
)

# Serve locally stored images
STORAGE_ROOT.mkdir(parents=True, exist_ok=True)

app.mount(
    "/storage",
    StaticFiles(directory=STORAGE_ROOT),
    name="storage",
)

# Routes
app.include_router(projects_router)
app.include_router(chat_router)
app.include_router(academy_router)
app.include_router(resource_router)


@app.get("/")
def root():
    return {"status": "ok"}

# Recover interrupted curriculum generation jobs
@app.on_event("startup")
def recover_generation():
    recovered = recover_interrupted_jobs()

    if recovered:
        print(
            f"Recovered {recovered} interrupted "
            "curriculum generation job(s)."
        )

# Recover interrupted learning resource jobs
@app.on_event("startup")
def recover_resource_discovery():

    recovered = recover_interrupted_resource_jobs()

    if recovered:
        print(
            f"Recovered {recovered} interrupted "
            "learning resource jobs."
        )