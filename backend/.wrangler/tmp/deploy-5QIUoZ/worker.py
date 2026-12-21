import os
from workers import WorkerEntrypoint
import asgi
from main import app
from updater import sync_all_daily_prices

def _load_env(env):
    for key in ("SUPABASE_URL", "SUPABASE_KEY", "GEMINI_API_KEY"):
        val = getattr(env, key, None)
        if val:
            os.environ[key] = str(val)

class Default(WorkerEntrypoint):
    async def fetch(self, request):
        _load_env(self.env)
        if "/api/" in request.url:
            return await asgi.fetch(app, request, self.env)
        return await self.env.ASSETS.fetch(request)

    async def scheduled(self, controller, env, ctx):
        _load_env(env)
        await sync_all_daily_prices()
