from dotenv import load_dotenv
load_dotenv()

import asyncio
import sys

def prepare_event_loop():
    if sys.platform == "win32":
        loop = asyncio.SelectorEventLoop()
    else:
        loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)


from main.robot.bot import build_application


def main():
    prepare_event_loop()
    application = build_application()
    application.run_polling()


if __name__ == "__main__":
    main()