"""Deploy the page to Modal with: modal deploy modal_app.py

The code is copied into the image without .env. The keys are sent separately, as a Modal secret.
"""

from pathlib import Path

import modal

HERE = Path(__file__).parent
FILES = ["about_me.md", "agent.py", "app.py", "config.py", "theme.py", "tools.py"]

image = modal.Image.debian_slim(python_version="3.12").pip_install_from_requirements(
    str(HERE / "requirements.txt")
)
for name in FILES:
    image = image.add_local_file(HERE / name, f"/root/{name}")
image = image.add_local_dir(HERE / "assets", "/root/assets")

app = modal.App("digital-twin")


@app.function(
    image=image,
    secrets=[modal.Secret.from_dotenv(__file__)],
    max_containers=1,  # one container, so every visitor shares the same chat server and daily limit
    scaledown_window=300,
    timeout=600,
)
@modal.concurrent(max_inputs=50)
@modal.asgi_app(label="noha-digital-twin")
def web():
    import gradio as gr
    from fastapi import FastAPI

    from app import demo
    from theme import CSS, THEME

    return gr.mount_gradio_app(FastAPI(), demo, path="/", theme=THEME, css=CSS, footer_links=[])
