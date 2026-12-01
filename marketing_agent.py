

import json
from pathlib import Path
from openai import OpenAI


client = OpenAI(base_url="http://localhost:11434/v1", api_key="ollama")
MODEL = "qwen2.5"

SYSTEM = """You are a marketing assistant for a small business.
Write clear, friendly, concise copy. When asked to produce content,
save it to files using the save_file tool.
Always use the exact filenames requested by the user
"""

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "read_file",
            "description": "Read a business or product file from the input folder",
            "parameters": {
                "type": "object",
                "properties": {"filename": {"type": "string"}},
                "required": ["filename"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "save_file",
            "description": "Save marketing content to a file in the output folder",
            "parameters": {
                "type": "object",
                "properties": {
                    "filename": {"type": "string"},
                    "content": {"type": "string"},
                },
                "required": ["filename", "content"],
            },
        },
    },
]

INPUT_DIR = Path("input")
OUTPUT_DIR = Path("output")
INPUT_DIR.mkdir(exist_ok=True)
OUTPUT_DIR.mkdir(exist_ok=True)


def run_tool(name: str, args: dict) -> str:
    if name == "read_file":
        path = INPUT_DIR / Path(args["filename"]).name
        return path.read_text(encoding="utf-8") if path.exists() else "File not found"
    if name == "save_file":
        path = OUTPUT_DIR / Path(args["filename"]).name
        path.write_text(args["content"], encoding="utf-8")
        return f"Saved to {path}"
    return f"Unknown tool: {name}"


def run_agent(task: str, max_steps: int = 8) -> str:
    messages = [
        {"role": "system", "content": SYSTEM},
        {"role": "user", "content": task},
    ]

    for _ in range(max_steps):
        response = client.chat.completions.create(
            model=MODEL, messages=messages, tools=TOOLS
        )
        msg = response.choices[0].message
        messages.append(msg.model_dump(exclude_none=True))

        if not msg.tool_calls:
            return msg.content or ""

        for call in msg.tool_calls:
            result = run_tool(call.function.name, json.loads(call.function.arguments))
            messages.append(
                {"role": "tool", "tool_call_id": call.id, "content": result}
            )

    raise RuntimeError("Agent did not finish within max_steps")


if __name__ == "__main__":
    task = (
        "Read product.txt from the input folder. Then write 3 Instagram posts about "
        "the most visited villages in Syunik for the product Syunik Dreams. "
        "Include one Instagram post about Syunik in winter, with a caption and a "
        "short photo idea describing which photo to use. "
        "Save the posts to posts.md and the winter post to winter_post.md."
    )

    print(run_agent(task))