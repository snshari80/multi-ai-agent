from app.graph.state import AgentState
from app.cache.redis_client import (redis_client, generating_cachekey)
import json
import time
from app.core.logger import logger


async def redis_cache(state: AgentState):
    start_time = time.time()

    session_id = state.get("session_id")
    query = state.get("user_query")
    emit = state.get("emit")

    cache_key = generating_cachekey(sessionid=session_id, query=query)

    cached_value = redis_client.get(cache_key)

    if cached_value:
        print(f"Redis cache -> {cached_value}")

        data = json.loads(cached_value)

        if emit:
            await emit("agent_progress", "redis", "composing final response....")
            logger.info("Composing final answers.")

            await emit(
                "agent_complete",
                "redis",
                "Response ready",
                data={
                    "response": data["response"],
                    "source_agent": "Redis",
                    "sources": data.get("sources", [])
                }
            )

        latency = int((time.time() - start_time) * 1000)
        logger.info(f"Author Process Completed -> {latency} ms")

        return {
            "redis_output": {
                "cache_hit": True,
                "cached_data": data
            },
            "agent_result": {
                "agent": "redis",
                "content": data["response"],
                "sources": data.get("sources", [])
            },
            "final_response": data["response"],
            "guardrail_flags": state.get("guardrail_flags", []),
            "latency_ms": {
                **state.get("latency_ms", {}),
                "author": f"{latency} ms"
            }
        }