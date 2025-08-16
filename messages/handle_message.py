import asyncio
from endpoint import check_user_registered
from messages.handle_message_type import handle_message_type
from agent import agent
from whatsapp_service import whatsapp_service

# async def save_list_messages(wa_id: str, ai_messages: list):
#     for ai_message in ai_messages:
#         try:
#             if ai_message.type == "human":
#                 loop = asyncio.get_event_loop()
#                 new_message = await loop.run_in_executor(None, save_message_to_db, (wa_id, None, ai_message.content, False, None, None, None, None))
                
#                 await connection_manager.send_message_to_all_users({
#                     "type": "message",
#                     **new_message,
#                     "created_at": str(new_message["created_at"])
#                 })

#             elif ai_message.type == "ai":
#                 loop = asyncio.get_event_loop()
#                 new_message = await loop.run_in_executor(None, save_message_to_db, (wa_id, wa_id, ai_message.content, True, None, None, None, json.dumps(ai_message.tool_calls)))

#                 await connection_manager.send_message_to_all_users({
#                     "type": "message",
#                     **new_message,
#                     "created_at": str(new_message["created_at"])
#                 })
                        
#             else:
#                 loop = asyncio.get_event_loop()
#                 await loop.run_in_executor(None, save_message_to_db, (wa_id, wa_id, ai_message.content, True, ai_message.name, ai_message.tool_call_id, json.dumps(ai_message.args), None))

#         except Exception as e:
#             print("Error on message:", e)

async def handle_message(wa_id: str, message: dict):
    try:
        loop = asyncio.get_event_loop()
        user = await loop.run_in_executor(None, check_user_registered, wa_id)
        print("User:", user)
        print("Message:", message)
        

        # Chatbot Disabled
        if user.get("enabled") is False:
            message_text = await handle_message_type(message)

            # await save_list_messages(wa_id, [
            #     HumanMessage(content=message_text)
            # ])
            
            return        
        
        message_id = message.get("id", None)
        message_type = message.get("type", None)

        if message_type in {"text", "audio", "reaction"}:
            # Message Text
            message_text = await handle_message_type(message)
            
            #Read
            await whatsapp_service.mark_as_read(message["id"])
            
            #Indicator
            await whatsapp_service.send_typing_indicator(message["id"])

            #LLM
            ai_messages = await agent(wa_id, user.get("id"), user.get("name"), message_text)
            
            print("ai_messages", ai_messages[1].content)

            await whatsapp_service.send_message(
                to=wa_id,
                body=ai_messages[1].content,
                message_id=message_id
            )

    except Exception as e:
        print("Error in handle_message:", e)