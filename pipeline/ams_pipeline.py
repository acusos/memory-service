from fastapi import FastAPI
from pydantic import BaseModel
import requests
import os

app = FastAPI(title="AMS Pipeline")

AMS_URL = os.getenv("AMS_URL", "http://192.168.20.112:8002/api")

class PipelineEvent(BaseModel):
    type: str
    data: dict

class PipelineResponse(BaseModel):
    type: str
    data: dict

@app.post("/pipeline")
async def handle_pipeline(event: PipelineEvent):
    """Handle pipeline events from Open WebUI."""
    
    if event.type == "chat:completion:start":
        messages = event.data.get("messages", [])
        
        # Get last user message
        last_user = ""
        for msg in reversed(messages):
            if msg.get("role") == "user":
                last_user = msg.get("content", "")
                break
        
        if last_user:
            try:
                # Fetch context from AMS
                resp = requests.get(
                    f"{AMS_URL}/context",
                    params={"question": last_user},
                    timeout=5
                )
                if resp.status_code == 200:
                    context = resp.json()
                    context_parts = []
                    
                    for mem in context.get("relevant_memories", [])[:5]:
                        if isinstance(mem, dict) and "text" in mem:
                            context_parts.append(f"[MEMORY] {mem['text']}")
                    
                    if context_parts:
                        context_text = "\n\n--- Relevant Context ---\n" + "\n".join(context_parts) + "\n--- End Context ---"
                        
                        # Inject as system message at the beginning
                        messages.insert(0, {
                            "role": "system",
                            "content": context_text
                        })
                        event.data["messages"] = messages
            except Exception as e:
                pass
    
    return PipelineResponse(type=event.type, data=event.data)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8003)
