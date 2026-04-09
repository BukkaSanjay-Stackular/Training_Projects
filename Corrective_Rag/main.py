from dotenv import load_dotenv
load_dotenv()
from graph.graph import app

print("Hello i am Stackular Chatbot")

result = app.invoke({
    "question": "who is the ceo and cto of the company",
    "chat_history": [],
})

print("\nAnswer:\n")
print(result["generation"])

if result.get("sources"):
    print("\nSources:\n")
    for i, s in enumerate(result["sources"], start=1):
        print(f"{i}. {s.get('source')}")