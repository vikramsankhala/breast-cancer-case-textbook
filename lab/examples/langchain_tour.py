"""LangChain v1 with a scripted stand-in model, so it runs offline."""

from langchain.agents import create_agent
from langchain.tools import tool
from langchain_core.language_models.fake_chat_models import GenericFakeChatModel
from langchain_core.messages import AIMessage
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langgraph.checkpoint.memory import InMemorySaver


class Scripted(GenericFakeChatModel):
    """Plays back prepared replies. A real chat model would decide for itself."""

    def bind_tools(self, tools, **kwargs):
        return self


prompt = ChatPromptTemplate.from_messages(
    [("system", "Explain to a beginner in one sentence."), ("human", "What is {term}?")]
)
chain = (
    prompt | Scripted(messages=iter(["Follow-up ended before the event."])) | StrOutputParser()
)
print("chain:", chain.invoke({"term": "censoring"}))


@tool
def usable_pairs(events: int, censored_after_all: int) -> int:
    """Count usable pairs when every censored patient outlasts every event."""
    return events * (events - 1) // 2 + events * censored_after_all


call = {"name": "usable_pairs", "args": {"events": 3, "censored_after_all": 1}, "id": "1"}
model = Scripted(
    messages=iter(
        [
            AIMessage(content="", tool_calls=[call]),
            AIMessage(content="There are 6 usable pairs."),
            AIMessage(content="You asked about usable pairs."),
        ]
    )
)
agent = create_agent(
    model,
    tools=[usable_pairs],
    system_prompt="Use the tool for arithmetic.",
    checkpointer=InMemorySaver(),  # memory, kept per thread_id
)
talk = {"configurable": {"thread_id": "learner-1"}}
for question in ("3 events and 1 censored. How many pairs?", "What did I ask?"):
    result = agent.invoke({"messages": [("human", question)]}, talk)
    print(
        "agent:", result["messages"][-1].content, f"({len(result['messages'])} messages kept)"
    )
