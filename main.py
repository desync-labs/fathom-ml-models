import os
from dotenv import load_dotenv
from fastapi import FastAPI

# Import env variables
load_dotenv("./.env")

# Create an instance of the FastAPI class
app = FastAPI()

# Endpoints
@app.get("/")
async def read_root():
    return {"message": "Hello, World!"}

@app.get("/version")
async def read_root():
    return {"version": os.environ["VERSION"]}
