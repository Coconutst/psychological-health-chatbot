
import logging
import json
import asyncio
import traceback
from datetime import datetime
from typing import Dict, Any, Optional, AsyncGenerator

from sqlalchemy.orm import Session

from app.core.tools.psychological_controller import psychological_controller
from app.core.memory.memory_manager import (
    get_conversation_buffer_memory,
    _buffer_memories
)
from app.services.conversation_service import ConversationService
from app.models.user import User

logger = logging.getLogger(__name__)

class ChatFlowService:
    """
    Service to handle the orchestration of the chat flow:
    - Managing history/memory
    - Calling the Psychological Controller
    - Saving to Database
    - Formatting responses
    """

    @staticmethod
    async def process_non_stream_chat(
        message: str,
        conversation_id: str,
        user: Optional[User],
        db: Session,
        model: str = "deepseek-chat"
    ) -> Dict[str, Any]:
        """
        Process a non-streaming chat request.
        """
        try:
            logger.info(f"[ChatFlow] Processing non-stream chat for conversation: {conversation_id}")

            # 1. Prepare Memory & History
            user_id = getattr(user, 'user_id', None) if user and not getattr(user, 'is_anonymous', False) else None

            buffer_memory = get_conversation_buffer_memory(
                session_id=conversation_id,
                user_id=user_id,
                load_historical_context=True
            )

            memory_variables = buffer_memory.load_memory_variables({})
            chat_history = memory_variables.get('chat_history', [])

            formatted_history = ChatFlowService._format_history(chat_history)

            logger.info(f"[ChatFlow] Loaded {len(formatted_history)} historical messages")

            # 2. Call Controller
            result = await psychological_controller.process_message(
                user_input=message,
                chat_history=formatted_history,
                timeout=30
            )

            response_content = result.get("response")
            if not response_content:
                raise ValueError("No response generated from controller")

            # 3. Persist to DB
            if user_id:
                ChatFlowService._save_interaction(
                    db=db,
                    conversation_id=conversation_id,
                    user_id=str(user_id),
                    user_message=message,
                    ai_message=response_content,
                    metadata=result.get("metadata", {}),
                    emotion=result.get("emotion"),
                    confidence=result.get("confidence", 0.5)
                )

                # Update Memory Cache
                ChatFlowService._update_memory_cache(
                    conversation_id=conversation_id,
                    user_id=str(user_id),
                    user_message=message,
                    ai_message=response_content
                )

            # 4. Format Response
            return ChatFlowService._format_api_response(
                conversation_id=conversation_id,
                message=message,
                response_content=response_content,
                model=model,
                result_metadata=result
            )

        except Exception as e:
            logger.error(f"[ChatFlow] Error in non-stream processing: {e}")
            raise e

    @staticmethod
    async def process_stream_chat(
        message: str,
        conversation_id: str,
        user: Optional[User],
        db: Session
    ) -> AsyncGenerator[str, None]:
        """
        Process a streaming chat request.
        """
        try:
            logger.info(f"[ChatFlow] Processing stream chat for conversation: {conversation_id}")

            yield f"data: {{\"type\": \"status\", \"message\": \"Processing your message...\"}}"

            # 1. Prepare Memory & History
            user_id = getattr(user, 'user_id', None) if user and not getattr(user, 'is_anonymous', False) else None

            buffer_memory = get_conversation_buffer_memory(
                session_id=conversation_id,
                user_id=user_id,
                load_historical_context=True
            )

            formatted_history = ChatFlowService._format_history(
                buffer_memory.load_memory_variables({}).get('chat_history', [])
            )

            # 2. Notify Tools Status
            tools_status = {
                "type": "tools_status",
                "message": "Starting LangChain Tools...",
                "tools": ["Intent Analysis", "Safety Check", "Retrieval", "Reranking", "Generation"],
                "status": "processing"
            }
            yield f"data: {json.dumps(tools_status, ensure_ascii=False)}"

            # 3. Call Controller
            result = await psychological_controller.process_message(
                user_input=message,
                chat_history=formatted_history,
                timeout=30
            )

            response_content = result.get("response")
            if not response_content:
                raise ValueError("No response generated from controller")

            # 4. Simulate Thinking Steps (Optional, based on original code)
            thinking_steps = [
                "🤔 Analyzing your question...",
                "📚 Retrieving psychological knowledge...",
                "🧠 Integrating information...",
                "💡 Preparing response..."
            ]
            for step in thinking_steps:
                thinking_data = {
                    "type": "thinking",
                    "content": step,
                    "conversation_id": conversation_id,
                    "timestamp": datetime.now().isoformat()
                }
                yield f"data: {json.dumps(thinking_data, ensure_ascii=False)}\n\n"
                await asyncio.sleep(0.3)

            # 5. Stream Response
            start_response_data = {
                "type": "response_start",
                "message": "💬 AI Response:",
                "conversation_id": conversation_id,
                "metadata": {
                    "intent": result.get("intent", "unknown"),
                    "emotion": result.get("emotion", "neutral"),
                    "confidence": result.get("confidence", 0.5),
                },
                "timestamp": datetime.now().isoformat()
            }
            yield f"data: {json.dumps(start_response_data, ensure_ascii=False)}\n\n"

            # Formatted text block
            formatted_response = f"\n{response_content}\n\n---\n\n📊 **Analysis**\n" \
                                 f"• Intent: {result.get('intent', 'unknown')}\n" \
                                 f"• Emotion: {result.get('emotion', 'neutral')}\n" \
                                 f"• Confidence: {result.get('confidence', 0.5):.1%}\n"

            for char in formatted_response:
                char_data = {
                    "type": "content",
                    "content": char,
                    "conversation_id": conversation_id,
                    "timestamp": datetime.now().isoformat()
                }
                yield f"data: {json.dumps(char_data, ensure_ascii=False)}\n\n"
                await asyncio.sleep(0.005)

            # 6. Persist to DB (After streaming is done)
            if user_id:
                try:
                    ChatFlowService._save_interaction(
                        db=db,
                        conversation_id=conversation_id,
                        user_id=str(user_id),
                        user_message=message,
                        ai_message=result.get("output", response_content), # Use output if available
                        metadata=result.get("metadata", {}),
                        emotion=result.get("emotion"),
                        confidence=result.get("confidence", 0.5)
                    )
                     # Update Memory Cache
                    ChatFlowService._update_memory_cache(
                        conversation_id=conversation_id,
                        user_id=str(user_id),
                        user_message=message,
                        ai_message=result.get("output", response_content)
                    )
                except Exception as e:
                    logger.error(f"[ChatFlow] Error saving to DB after stream: {e}")

            yield "data: [DONE]\n\n"

        except Exception as e:
            logger.error(f"[ChatFlow] Error in stream processing: {e}")
            logger.error(traceback.format_exc())
            # In stream, we can yield an error message if the stream hasn't closed
            raise e

    @staticmethod
    def _format_history(chat_history):
        """Format LangChain history messages to list of dicts."""
        formatted = []
        for message in chat_history:
            if hasattr(message, 'type'):
                role = "human" if message.type == "human" else "assistant"
            else:
                role = "human" if message.__class__.__name__ == "HumanMessage" else "assistant"

            formatted.append({
                "role": role,
                "content": message.content
            })
        return formatted

    @staticmethod
    def _save_interaction(db, conversation_id, user_id, user_message, ai_message, metadata, emotion, confidence):
        """Save the conversation interaction to the database."""
        conversation_service = ConversationService(db)

        # Ensure conversation exists
        conversation = conversation_service.get_conversation(conversation_id)
        if not conversation:
            conversation = conversation_service.create_conversation(
                conversation_id=conversation_id,
                user_id=user_id,
                title=user_message[:30] + ('...' if len(user_message) > 30 else '')
            )

        # Add messages
        conversation_service.add_message(
            conversation_id=conversation_id,
            role="human",
            content=user_message
        )
        conversation_service.add_message(
            conversation_id=conversation_id,
            role="assistant",
            content=ai_message,
            metadata=metadata
        )

        # Update Emotion Profile
        if emotion and emotion != "unknown":
            conversation_service.update_user_emotion_profile(
                user_id=user_id,
                emotion=emotion,
                confidence=confidence,
                emotion_context={
                    "conversation_id": conversation_id,
                    "message_content": user_message[:100]
                }
            )

    @staticmethod
    def _update_memory_cache(conversation_id, user_id, user_message, ai_message):
        """Update the in-memory LangChain memory cache."""
        try:
            cache_key = f"{conversation_id}_{user_id}"
            if cache_key in _buffer_memories:
                buffer_memory = _buffer_memories[cache_key]
                buffer_memory.chat_memory.add_user_message(user_message)
                buffer_memory.chat_memory.add_ai_message(ai_message)
        except Exception as e:
            logger.error(f"[ChatFlow] Failed to update memory cache: {e}")

    @staticmethod
    def _format_api_response(conversation_id, message, response_content, model, result_metadata):
        """Format the JSON response for non-streaming requests."""
        return {
            "id": f"chatcmpl-{conversation_id}",
            "object": "chat.completion",
            "created": int(datetime.now().timestamp()),
            "model": model,
            "choices": [
                {
                    "index": 0,
                    "message": {
                        "role": "assistant",
                        "content": response_content
                    },
                    "finish_reason": "stop"
                }
            ],
            "usage": {
                "prompt_tokens": len(message.split()),
                "completion_tokens": len(response_content.split()),
                "total_tokens": len(message.split()) + len(response_content.split())
            },
            "system_fingerprint": "psychological-health-chatbot",
            "metadata": {
                "conversation_id": conversation_id,
                "intent": result_metadata.get("intent", "unknown"),
                "emotion": result_metadata.get("emotion", "neutral"),
                "confidence": result_metadata.get("confidence", 0.5),
                "execution_time": result_metadata.get("execution_time", 0)
            }
        }
