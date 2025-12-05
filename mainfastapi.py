from fastapi import FastAPI, HTTPException, File, UploadFile, Form, Request
from fastapi.middleware.cors import CORSMiddleware
import tempfile, shutil, os, asyncio
from no_use_crew import crew

app = FastAPI(title="AI File + Message API")

# Allow frontend calls
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # For development; restrict later
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/run_crew")
async def run_crew(
    request: Request,
    message: str = Form(None),
    file: UploadFile = File(None)
):
    try:
        file_path = None
        temp_dir = tempfile.mkdtemp()
        content_type = request.headers.get("content-type", "")

        # 🧩 Case 1: multipart/form-data (React FormData)
        if content_type.startswith("multipart/form-data"):
            if file:
                file_path = os.path.join(temp_dir, file.filename)
                with open(file_path, "wb") as buffer:
                    shutil.copyfileobj(file.file, buffer)

        # 🧩 Case 2: Raw binary upload (React sends Blob)
        elif content_type.startswith("application/octet-stream"):
            raw_data = await request.body()
            file_path = os.path.join(temp_dir, "uploaded_file.bin")
            with open(file_path, "wb") as f:
                f.write(raw_data)
            message = request.query_params.get("message", message or "No message provided")

        # 🧩 Case 3: JSON body only
        elif content_type.startswith("application/json"):
            json_data = await request.json()
            message = json_data.get("message", message)

        else:
            # Instead of raising, handle gracefully
            raise HTTPException(status_code=400, detail=f"Unsupported Content-Type: {content_type}")

        # 🧠 Ensure we have a message
        if not message:
            message = "No message provided"

        # ✅ Run CrewAI (sync function inside async FastAPI)
        loop = asyncio.get_running_loop()
        result = await loop.run_in_executor(
            None,
            lambda: crew.kickoff(inputs={"message": message, "file_path": file_path})
        )

        # ✅ Clean up temp dir
        if temp_dir and os.path.exists(temp_dir):
            shutil.rmtree(temp_dir, ignore_errors=True)

        return {"status": "success", "input": message, "result": str(result)}

    except HTTPException:
        raise
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))
