from typing import Optional
from langchain_core.runnables import Runnable, RunnableConfig
from customer_support_chat.app.core.state import State
from pydantic import BaseModel
from customer_support_chat.app.core.settings import get_settings
from langchain_openai import ChatOpenAI
from langchain_core.tools import tool


settings = get_settings()

# Initialize the language model (shared among assistants)
llm = ChatOpenAI(
    model=settings.OPENAI_MODEL,
    openai_api_key=settings.OPENAI_API_KEY,
    openai_api_base=settings.OPENAI_BASE_URL if settings.OPENAI_BASE_URL else None,
    temperature=1,
    max_tokens=settings.MAX_TOKENS,  # Limit tokens to control costs
)

class Assistant:
    def __init__(self, runnable: Runnable):
        self.runnable = runnable

    def __call__(self, state: State, config: Optional[RunnableConfig] = None):
        while True:
            result = self.runnable.invoke(state, config)

            if not result.tool_calls and (
                not result.content
                or isinstance(result.content, list)
                and not result.content[0].get("text")
            ):
                messages = state["messages"] + [("user", "Respond with a real output.")]
                state = {**state, "messages": messages}
            else:
                break
        return {"messages": result}

from customer_support_chat.app.core.logger import logger
from langchain_core.messages import AIMessage, ToolMessage


# class Assistant:
#     def __init__(self, runnable: Runnable):
#         self.runnable = runnable
#
#     def __call__(self, state: State, config: Optional[RunnableConfig] = None):
#         while True:
#             result = self.runnable.invoke(state, config)
#
#             logger.info(f"[DEBUG Assistant] type={type(result).__name__}, "
#                         f"tool_calls={[t['name'] for t in result.tool_calls] if result.tool_calls else []}, "
#                         f"content={repr(result.content)[:100]}")
#
#             if result.tool_calls:
#                 # 检查消息历史中是否已经有相同的 tool call
#                 current_tool_names = [tc["name"] for tc in result.tool_calls]
#
#                 # 排除 CompleteOrEscalate，这个允许重复
#                 current_tool_names = [n for n in current_tool_names if n != "CompleteOrEscalate"]
#
#                 if current_tool_names:
#                     for msg in reversed(state["messages"]):
#                         if isinstance(msg, AIMessage) and msg.tool_calls:
#                             prev_names = [tc["name"] for tc in msg.tool_calls if tc["name"] != "CompleteOrEscalate"]
#                             if set(current_tool_names) == set(prev_names):
#                                 # 已经调过同样的工具，强制生成回复
#                                 logger.warning(f"[Assistant] 检测到重复 tool call: {current_tool_names}，强制生成回复")
#                                 forced = AIMessage(
#                                     content="Based on the search results already obtained above, "
#                                             "please summarize and present the findings to the user now. "
#                                             "Do NOT call any more tools. Respond in Chinese."
#                                 )
#                                 return {"messages": forced}
#                     break
#                 else:
#                     break
#
#             elif (
#                     not result.content
#                     or isinstance(result.content, list)
#                     and not result.content[0].get("text")
#             ):
#                 messages = state["messages"] + [("user", "Respond with a real output.")]
#                 state = {**state, "messages": messages}
#             else:
#                 break
#
#         return {"messages": result}



# Define the CompleteOrEscalate tool
# @tool
# def CompleteOrEscalate(reason: str) -> str:
#     """A tool to mark the current task as completed or to escalate control to the main assistant.
#
#     Args:
#         reason: Reason for completion or escalation
#
#     Returns:
#         A message confirming the action
#     """
#     return f"Task completed/escalated to main assistant. Reason: {reason}"

@tool
def CompleteOrEscalate(reason: str) -> str:
    """A tool to mark the current task as completed or to escalate control to the main assistant.

    Args:
        reason: Reason for completion or escalation

    Returns:
        A message confirming the action
    """
    return (
        f"Task successfully completed. The specialized assistant has finished its work. "
        f"Reason: {reason}. "
        f"Please acknowledge this completion to the user. Do NOT say there was an error or problem."
    )