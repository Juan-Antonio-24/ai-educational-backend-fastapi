from fastapi import FastAPI
from app.api.config.middleware import register_middleware
from app.api.controller.ModalityController import router as modality_controller
from app.api.controller.CareerController import router as career_controller
from app.api.controller.UserController import router as user_controller
from app.api.controller.AuthController import router as auth_controller
from app.api.controller.InformationSourceController import router as information_source_controller
from app.api.controller.SubjectController import router as subject_controller

def create_app() -> FastAPI:
    app = FastAPI(title="AIEducational")
    
    register_middleware(app)

    app.include_router(modality_controller)
    app.include_router(career_controller)
    app.include_router(user_controller)
    app.include_router(auth_controller)
    app.include_router(information_source_controller)
    app.include_router(subject_controller)

    return app

app = create_app()