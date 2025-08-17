import re
from langgraph.checkpoint.memory import MemorySaver
from langgraph.prebuilt import create_react_agent
from langchain_core.messages import HumanMessage, AIMessage
from llm import llm
from tools import tools

system_message = ""

with open("system_prompt.txt", "r", encoding="utf-8") as file:
    system_message = file.read()

memory = MemorySaver()

async def agent(wa_id: str, user_id: int, name: str, query: str) -> list:
    langgraph_agent_executor = create_react_agent(
        model=llm,
        tools=tools,
        prompt=system_message,
        checkpointer=memory,
        debug=False
    )

    config = {"configurable": {"thread_id": wa_id, "wa_id": wa_id, "name": name, "user_id": user_id}}

    messages = await langgraph_agent_executor.ainvoke({"messages": [("user", query)]}, config)
    
    last_message_content = messages["messages"][-1].content if messages["messages"] else ""
    
    if re.search(r"Asi va tu carrito:", last_message_content.strip()):
        return None
    
    if re.search(r"Imagen de la prenda enviada:", last_message_content.strip()):
        return None

    return [
        HumanMessage(content=query),
        AIMessage(content=messages["messages"][-1].content)
    ]