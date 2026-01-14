import asyncio
import uvicorn
from pathlib import Path
from core import Core
from api.app import create_app

PLUGINS_DIR = Path("plugins")
HOST = ""
PORT = 8123
LOG_LEVEL = "info"

async def main():
    core = Core()
    app = create_app(core)

    # load all plugins from plugins/
    for plugin_file in PLUGINS_DIR.glob("*.py"):
        try:
            name = await core.plugins.load(str(plugin_file))
            print(f"Loaded plugin: {name}")
        except Exception as e:
            print(f"Failed to load {plugin_file.name}: {e}")

    # set up web server
    config = uvicorn.Config(app, host=HOST, port=PORT, log_level=LOG_LEVEL)
    server = uvicorn.Server(config)

    await server.serve()

    try:
        await asyncio.Event().wait()
    except KeyboardInterrupt:
        print("Shutting down...")
        core.cleanup()

        # unload plugins
        for plugin in core.plugins.list():
            await core.plugins.unload(plugin["name"])

if __name__ == "__main__":
    asyncio.run(main())