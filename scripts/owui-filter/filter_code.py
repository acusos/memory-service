# OWUI Filter - Injects AMS memories into prompts
# This needs to be inserted into OWUI's 'function' table

import requests
AMS_URL = "http://192.168.20.112:8002/api"
class Filter:
    async def inlet(self, body, __user__):
        try:
            messages = body.get("messages", [])
            last_user = ""
            for m in reversed(messages):
                if m.get("role") == "user":
                    last_user = m.get("content", "")
                    break
            if last_user:
                r = requests.get(f"{AMS_URL}/context", params={"question": last_user}, timeout=5)
                if r.status_code == 200:
                    ctx = r.json()
                    parts = [x["text"] for x in ctx.get("relevant_memories", [])[:5] if isinstance(x, dict) and "text" in x]
                    if parts:
                        NL = chr(10)
                        text = NL.join(parts)
                        messages.insert(0, {"role": "system", "content": "--- Context ---" + NL + text + NL + "--- End ---"})
                        body["messages"] = messages
        except:
            pass
        return body
