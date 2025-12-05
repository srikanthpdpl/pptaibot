from fastapi import FastAPI, HTTPException, File, UploadFile, Form, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse, FileResponse
import tempfile, shutil, os, asyncio, json, sys, threading
# from crew import crew, run_filtered_crew
from crew import crew
# from no_use_crew import CrewRunner
import yaml, re

app = FastAPI(title="CrewAI Document → PPT Service")

# --- CORS setup ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# --- TEMP directory to store generated files ---
GENERATED_DIR = os.path.join(os.getcwd(), "generated_presentations")
os.makedirs(GENERATED_DIR, exist_ok=True)

ansi_escape = re.compile(r'\x1B(?:[@-Z\\-_]|\[[0-?]*[ -/]*[@-~])')

# --- Stream progress to React via Server-Sent Events (SSE) ---
@app.post("/run_crew")
async def run_crew(message: str = Form(...), file: UploadFile = File(None)):
    try:
        temp_dir = tempfile.mkdtemp()
        file_path = None

        if file:
            file_path = os.path.join(temp_dir, file.filename)
            with open(file_path, "wb") as buffer:
                shutil.copyfileobj(file.file, buffer)

        read_fd, write_fd = os.pipe()

        async def event_stream():
            # Step 1️⃣ - Extract text
            yield f"data: Extracting text from {file.filename}...\n\n"
            # await asyncio.sleep(0.5)
            # yield f"data: Reading the Content\n\n"
            # await asyncio.sleep(0.5)
            # yield f"data: Data Anonymising...\n\n"
            # await asyncio.sleep(0.5)
            # yield f"data: Sending Anonymised data to LLM..\n\n"
            # await asyncio.sleep(0.5)
            # yield f"data: Extracting response from LLM\n\n"
            # await asyncio.sleep(0.5)
            # yield f"data: Generating PPT\n\n"
            # await asyncio.sleep(0.5)


            # Step 2️⃣ - Run Crew in executor (blocking)
            # loop = asyncio.get_running_loop()
            # result = await loop.run_in_executor(
            #     None,
            #     lambda: crew.kickoff(inputs={"message": message, "file_path": file_path})
            # )
            def run_crew_and_capture():
                os.dup2(write_fd, sys.stdout.fileno())

                try:
                    crew.kickoff(inputs={"message": message, "file_path": file_path})
                    # run_filtered_crew(crew, inputs={"message": message, "file_path": file_path})
                except Exception as e:
                    print(f"Error in Crew: {e}")
                finally:
                    os.close(write_fd)

            # Start CrewAI in a separate thread
            thread = threading.Thread(target=run_crew_and_capture)
            thread.start()
            # Async read from the pipe
            loop = asyncio.get_running_loop()
            with os.fdopen(read_fd) as pipe:
                while True:
                    line = await loop.run_in_executor(None, pipe.readline)
                    if not line:
                        break
                    # 🧹 Strip ANSI escape sequences and box drawing
                    clean_line = ansi_escape.sub('', line)
                    clean_line = clean_line.replace('╭', '').replace('╰', '').replace('│', '').replace('─', '').strip()
                    clean_line = clean_line.replace('🤖 Agent Started ╮',"").replace('╯','').replace('🔧 Agent Tool Execution ╮','')
                    if clean_line:
                        if clean_line.__contains__("Crew mission completed"):
                            break
                        yield f"data: {clean_line}\n\n"

            # Wait for thread to finish
            thread.join()


            # # The final task generates the PowerPoint and returns the PPT path
            # if isinstance(result, dict) and "result" in result:
            #     ppt_path = result["result"]
            # else:
            #     ppt_path = str(result)

            ppt_path = os.path.join(os.getcwd(), "summary_output.pptx")
            # # # Step 3️⃣ - Move PPT into a public folder
            final_path = os.path.join(GENERATED_DIR, os.path.basename(ppt_path))
            shutil.move(ppt_path, final_path)

            # # Step 4️⃣ - Generate downloadable link
            ppt_link = f"https://pptaibot-production.up.railway.app/download_ppt?filename={os.path.basename(final_path)}"

            # # Step 5️⃣ - Send success event
            yield f"data: Presentation ready!\n\n"
            yield f"data: Download here: {ppt_link}\n\n"
            yield "data: [DONE]\n\n"

        return StreamingResponse(event_stream(), media_type="text/event-stream")

    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))


# --- Download endpoint ---
@app.get("/download_ppt")
async def download_ppt(filename: str):
    ppt_path = os.path.join(GENERATED_DIR, filename)
    if not os.path.exists(ppt_path):
        raise HTTPException(status_code=404, detail="File not found")
    return FileResponse(ppt_path, filename=filename, media_type="application/vnd.openxmlformats-officedocument.presentationml.presentation")


# Load agents + tasks YAML
# Paths to config files
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
AGENTS_FILE = os.path.join(BASE_DIR, "config", "agents.yaml")
TASKS_FILE = os.path.join(BASE_DIR, "config", "tasks.yaml")

# Load YAML configs
with open(AGENTS_FILE, "r") as f:
    agents_config = yaml.safe_load(f)

with open(TASKS_FILE, "r") as f:
    tasks_config = yaml.safe_load(f)

# @app.post("/process-doc")
# async def process_doc(file: UploadFile):
#
#     async def stream_progress():
#
#         async def callback(message):
#             yield f"data:{json.dumps(message)}\n\n"   # <-- SEND AFTER EACH TASK
#
#         crew = CrewRunner(agents_config, tasks_config)
#         final_output = await crew.run_and_report(callback)
#
#         yield f"data:{json.dumps({'status':'finished','output':final_output})}\n\n"
#
#     return StreamingResponse(stream_progress(), media_type="text/event-stream")
