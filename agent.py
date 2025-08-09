from langchain_core.prompts import ChatPromptTemplate
from langchain_core.messages import HumanMessage, AIMessage
from langchain.agents import create_tool_calling_agent, AgentExecutor
from llm import llm
from tools import tools
from endpoint import format_messages

with open("system_prompt.txt", "r", encoding="utf-8") as file:
    system_prompt = file.read()

async def agent(user_id: int, user_name: str, wa_id: str, user_messages: list, human_prompt: str):
    prompt_template = ChatPromptTemplate.from_messages(
        [
            ("system", system_prompt),
            ("placeholder", "{chat_history}"),
            ("human", "{input}"),
            ("placeholder", "{agent_scratchpad}"),
        ]
    )

    agent = create_tool_calling_agent(llm, tools, prompt_template)

    agent_executor = AgentExecutor(agent=agent, tools=tools, verbose=False)

    ai_response = await agent_executor.ainvoke({
        "input": human_prompt,
        "chat_history": format_messages(messages=user_messages),
        "user_id": str(user_id),
        "user_name": user_name,
        "whatsapp_id": wa_id
    })
    
    return [
        HumanMessage(content=human_prompt),
        AIMessage(content=ai_response["output"])
    ]