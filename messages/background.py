import json
import asyncio
from connection_manager import connection_manager
from endpoint import save_message_to_db

async def background(wa_id: str, ai_messages: list):
    for ai_message in ai_messages:
        try:
            if ai_message.type == "human":
                loop = asyncio.get_event_loop()
                new_message = await loop.run_in_executor(None, save_message_to_db, (wa_id, None, ai_message.content, False, None, None, None, None))
                
                await connection_manager.send_message_to_all_users({
                    "type": "message",
                    **new_message,
                    "created_at": str(new_message["created_at"])
                })

            elif ai_message.type == "ai":
                loop = asyncio.get_event_loop()
                new_message = await loop.run_in_executor(None, save_message_to_db, (wa_id, wa_id, ai_message.content, True, None, None, None, json.dumps(ai_message.tool_calls)))

                await connection_manager.send_message_to_all_users({
                    "type": "message",
                    **new_message,
                    "created_at": str(new_message["created_at"])
                })
        except Exception as e:
            print("Error save message:", e)