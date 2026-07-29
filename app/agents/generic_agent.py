from app.graph.state import AgentState
import time
from app.core.logger import logger
from langchain_core.prompts import ChatPromptTemplate
from app.config.prompt_setting import get_prompts
from app.service.llm_service import get_openaillm
import asyncio
from app.service.memory_service import rewrite_query_with_context

agent_prompt = get_prompts.prompt
base_prompt = agent_prompt["generic_agent"]

llm = get_openaillm()

_SYNTHESIS_PROMPT = """
{base_prompt}

User Questions:{query}

Answer:
"""

async def generic_agent(state:AgentState):
    start_time = time.time()
    emit = state.get("emit",{})
    question = state.get("user_query","")
    message = state.get("messages")
    
    rewrite_query = await rewrite_query_with_context(message,question,llm)

    if emit:
        await emit("agent_progress","generic" ,"Process the user query")
        logger.info(f"Generic Agent Compossing the answer")

    prompt = ChatPromptTemplate.from_template(_SYNTHESIS_PROMPT)
    chain = prompt | llm
    response = await asyncio.to_thread(chain.invoke,{
        'base_prompt':base_prompt,
        "query":rewrite_query
    })
    latency = int((time.time() - start_time)*1000)
    logger.info(f"Genric Process Completed ->{latency} ms")

    return ({
        "genric_output":{ "answer" : response.content},
        "agent_result":{
            "agent": "generic",
            "content" : response.content,
        },
        "latency_ms": { **state.get("latency_ms",{}), "knowledge" :f"{latency} ms"},
    })