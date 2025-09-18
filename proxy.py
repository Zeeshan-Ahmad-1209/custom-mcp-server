import subprocess
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.responses import JSONResponse

# MCP server ko start karne ka command
MCP_COMMAND = [
    "uv",
    "run",
    "mcp",
    "run",
    "mcp_server.py"
]

process = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    global process
    # Startup event
    process = subprocess.Popen(
        MCP_COMMAND,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )
    print("✅ MCP Server started inside proxy")

    yield  # App is running

    # Shutdown event
    if process:
        process.terminate()
        print("🛑 MCP Server stopped")

app = FastAPI(lifespan=lifespan)

@app.get("/")
async def root():
    return {"message": "MCP Proxy is running"}

@app.get("/health")
async def health_check():
    if process and process.poll() is None:
        return {"status": "ok"}
    return JSONResponse(status_code=500, content={"status": "MCP server not running"})
