from langchain_core.messages import AIMessage, ToolMessage


def format_agent_output(result):
    texts = []
    for msg in result["messages"]:
        if isinstance(msg, AIMessage):
            if isinstance(msg.content, list):
                for c in msg.content:
                    if isinstance(c, dict) and "text" in c:
                        texts.append(c["text"])
            else:
                texts.append(msg.content)
        elif isinstance(msg, ToolMessage):
            texts.append(f"🔎 Tool Used ({msg.name})")
    return "\n".join(texts)