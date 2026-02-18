import os
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from dotenv import load_dotenv

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

load_dotenv()

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
static_dir = os.path.join(BASE_DIR, "static")
templates_dir = os.path.join(BASE_DIR, "templates")
os.makedirs(static_dir, exist_ok=True)
os.makedirs(templates_dir, exist_ok=True)

APP_NAME   = "research_agent_pro"
USER_ID    = "web_user"
SESSION_ID = "default_session"

agent          = None
runner         = None
session_service = None

# Step 1: Load agent
try:
    from agents.researcher import get_research_agent
    agent = get_research_agent()
    logger.info("✅ Agent loaded successfully")
except Exception as e:
    logger.critical(f"❌ AGENT LOAD FAILED: {e}", exc_info=True)

# Step 2: Load Runner
if agent:
    try:
        from google.adk.runners import Runner
        from google.adk.sessions import InMemorySessionService

        session_service = InMemorySessionService()
        runner = Runner(
            agent=agent,
            app_name=APP_NAME,
            session_service=session_service,
        )
        logger.info("✅ Runner initialised successfully")
    except Exception as e:
        logger.critical(f"❌ RUNNER INIT FAILED: {e}", exc_info=True)


# Step 3: Use modern lifespan instead of deprecated on_event
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    if session_service:
        try:
            await session_service.create_session(
                app_name=APP_NAME,
                user_id=USER_ID,
                session_id=SESSION_ID,
            )
            logger.info("✅ Default session created")
        except Exception as e:
            logger.warning(f"Session pre-create skipped: {e}")
    yield
    # Shutdown (nothing to clean up)


app = FastAPI(lifespan=lifespan)
app.mount("/static", StaticFiles(directory=static_dir), name="static")
templates = Jinja2Templates(directory=templates_dir)


@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


@app.post("/chat")
async def chat(message: str = Form(...)):
    if not agent:
        return JSONResponse({"error": "Agent failed to load. Check server logs."}, status_code=503)
    if not runner:
        return JSONResponse({"error": "Runner failed to initialise. Check server logs."}, status_code=503)

    try:
        from google.genai import types

        user_content = types.Content(
            role="user",
            parts=[types.Part(text=message)],
        )

        answer = ""

        async for event in runner.run_async(
            user_id=USER_ID,
            session_id=SESSION_ID,
            new_message=user_content,
        ):
            if event.is_final_response():
                if event.content and event.content.parts:
                    answer = event.content.parts[0].text
                break

        if not answer:
            answer = "Agent returned an empty response. Please try again."

        return JSONResponse({"answer": answer})

    except Exception as e:
        logger.error(f"❌ Chat error: {e}", exc_info=True)
        return JSONResponse({"error": str(e)}, status_code=500)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8080, log_level="info")