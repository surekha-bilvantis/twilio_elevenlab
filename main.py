# # main.py
# import logging
# import uvicorn
# from fastapi import FastAPI
# from starlette.middleware.base import BaseHTTPMiddleware
# from config import Config
# from twilio_routes import router

# import sys
# import os
# sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# app = FastAPI()
# app.include_router(router)
# logging.basicConfig(level=logging.INFO)

# @app.middleware("http")
# async def log_requests(request, call_next):
#     logging.info(f"{request.method} {request.url}")
#     response = await call_next(request)
#     return response

# def run():
#     uvicorn.run("main:app", host="0.0.0.0", port=Config.PORT, reload=(Config.ENVIRONMENT=="development"))

# if __name__ == "__main__":
#     run()



################################

# main.py
# import logging
import uvicorn
from fastapi import FastAPI
from starlette.middleware.base import BaseHTTPMiddleware
from twilio_elevenlab.config import Config
from twilio_elevenlab.twilio_routes import router
from twilio_elevenlab.logger import setup_logger

logger = setup_logger()
app = FastAPI()
app.include_router(router)

logger.info("Application starting up.")
logger.debug(f"Environment: {Config.ENVIRONMENT}, Port: {Config.PORT}")

@app.middleware("http")
async def log_requests(request, call_next):
    logger.info(f"Received API request: {request.method} {request.url}")
    response = await call_next(request)
    logger.info(f"API request completed with status: {response.status_code}")
    return response

if __name__ == "__main__":
    logger.info("Running Uvicorn server.")
    uvicorn.run(
        "main:app", 
        host="0.0.0.0", 
        port=Config.PORT, 
        reload=(Config.ENVIRONMENT == "development")
    )

