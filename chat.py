import os
import asyncio
from contextlib import asynccontextmanager
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from camel.toolkits.mcp_toolkit import MCPToolkit
from camel.utils.mcp_client import MCPClient, ServerConfig
from camel.agents import ChatAgent
from camel.models import ModelFactory
from camel.types import ModelPlatformType

load_dotenv()

CIVIC_URL = os.environ.get("CIVIC_URL", "https://nexus.civic.com/hub/mcp")
CIVIC_TOKEN = os.environ["CIVIC_TOKEN"]

toolkit = None
tools = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    global toolkit, tools
    client = MCPClient(config=ServerConfig(url=CIVIC_URL, headers={"Authorization": f"Bearer {CIVIC_TOKEN}"}))
    toolkit = MCPToolkit(clients=[client])
    await toolkit.connect()
    tools = toolkit.get_tools()
    print(f"Loaded {len(tools)} tools from Civic")
    yield
    await toolkit.disconnect()

app = FastAPI(lifespan=lifespan)

HTML = """<!DOCTYPE html><html><head><title>CAMEL-AI + Civic</title><style>body{font-family:system-ui;max-width:800px;margin:40px auto;padding:0 20px;background:#f5f5f5}#chat{background:white;border-radius:8px;padding:20px;min-height:400px;margin-bottom:16px;overflow-y:auto}.msg{margin:8px 0;padding:8px 12px;border-radius:6px}.user{background:#e3f2fd;text-align:right}.assistant{background:#f3e5f5}#input-row{display:flex;gap:8px}#input{flex:1;padding:10px;border:1px solid #ddd;border-radius:6px;font-size:14px}button{padding:10px 20px;background:#6366f1;color:white;border:none;border-radius:6px;cursor:pointer}</style></head><body><h2>CAMEL-AI + Civic MCP Hub</h2><div id="chat"></div><div id="input-row"><input id="input" placeholder="Ask something..." onkeydown="if(event.key==='Enter')send()"><button onclick="send()">Send</button></div><script>async function send(){const i=document.getElementById('input'),c=document.getElementById('chat'),m=i.value.trim();if(!m)return;i.value='';c.innerHTML+=`<div class="msg user">${m}</div>`;const r=await fetch('/chat',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({message:m})});const d=await r.json();c.innerHTML+=`<div class="msg assistant">${d.response}</div>`;c.scrollTop=c.scrollHeight;}</script></body></html>"""

class ChatRequest(BaseModel):
    message: str

@app.post("/chat")
async def chat(req: ChatRequest):
    model = ModelFactory.create(model_platform=ModelPlatformType.ANTHROPIC, model_type="claude-sonnet-4-6")
    agent = ChatAgent(system_message="You are a helpful assistant.", model=model, tools=tools)
    response = agent.step(req.message)
    return {"response": response.msgs[0].content}

@app.get("/")
async def root():
    return HTMLResponse(HTML)
