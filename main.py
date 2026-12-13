import os

from fastapi import FastAPI
from database import init_db
import webhook
import commands.leaderboard_cmd  # noqa: F401  (importing registers /leaderboard)
import commands.top10
import commands.games_cmd  # noqa: F401
import commands.stats_cmd


app = FastAPI(title="WhatsApp Group Engagement Bot")

init_db()

app.include_router(webhook.router)


@app.get("/health")
def health():
    return {"status": "ok"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=int(os.getenv("PORT", 8000)))