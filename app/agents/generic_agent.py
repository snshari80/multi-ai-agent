from app.graph.state import AgentState
import time
from app.core.logger import logger
from langchain_core.prompts import ChatPromptTemplate
from app.config.prompt_setting import get_prompts
from app.service.llm_service import get_openaillm
import asyncio

agent_prompt = get_prompts.prompt
base_prompt = agent_prompt["generic_agent"]

_SYNTHESIS_PROMPT = """
{base_prompt}

User Questions:{query}

Answer:
"""

async def generic_agent(state:AgentState):
    start_time = time.time()
    emit = state.get("emit",{})
    question = state.get("user_query","")

    if emit:
        await emit("agent_progress","generic" ,"Process the user query")
        logger.info(f"Generic Agent Compossing the answer")

    prompt = ChatPromptTemplate.from_template(_SYNTHESIS_PROMPT)
    chain = prompt | get_openaillm()
    response = await asyncio.to_thread(chain.invoke,{
        'base_prompt':base_prompt,
        "query":question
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