from fastapi import FastAPI, HTTPException

app = FastAPI(title="FastMCP Server")


@app.get("/")
async def read_root():
    return {"message": "Welcome to the FastMCP Server! Use /tool/<tool_name> to POST requests."}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)