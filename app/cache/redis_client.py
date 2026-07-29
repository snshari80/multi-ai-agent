import redis
import hashlib
from app.graph.state import AgentState

redis_client = redis.Redis(
    host="localhost", port=6379, decode_responses=True
)

def generating_cachekey(sessionid:str,query:str)->str:
    query_hash = hashlib.sha256(query.encode()).hexdigest()
    return f"{sessionid}:{query_hash}"

async def check_redis_cached(state: AgentState):
    session_id = state.get("session_id")
    query = state.get("user_query")
    cache_key = generating_cachekey(sessionid=session_id, query=query)
    cached_value = redis_client.get(cache_key)

    if cached_value:
        return True
    else:
        return False