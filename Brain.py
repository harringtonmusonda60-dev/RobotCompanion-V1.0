import json
import urllib.error
import urllib.request

MODEL = "qwen3:1.7b"
OLLAMA_CHAT_URL = "http://localhost:11434/api/chat"

SYSTEM_MESSAGE = (
    "You are Pluto, a friendly desktop robot companion. "
    "Give clear, helpful, concise answers. You are running offline, "
    "so be honest if a question needs current internet information."
)

conversation = [
    {"role": "system", "content": SYSTEM_MESSAGE}
]


def reply(user_message: str) -> str:
    conversation.append({"role": "user", "content": user_message})

    request_body: dict[str, object] = {
        "model": MODEL,
        "messages": conversation,
        "stream": False
    }

    request = urllib.request.Request(
        OLLAMA_CHAT_URL,
        data=json.dumps(request_body).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST"
    )

    try:
        with urllib.request.urlopen(request, timeout=180) as response:
            result = json.loads(response.read().decode("utf-8"))
    except urllib.error.URLError as error:
        conversation.pop()
        raise RuntimeError(
            "I couldn't reach Ollama. Make sure it is installed and running."
        ) from error

    answer = result["message"]["content"]
    conversation.append({"role": "assistant", "content": answer})

    if len(conversation) > 9:
        conversation[:] = [conversation[0]] + conversation[-8:]

    return answer