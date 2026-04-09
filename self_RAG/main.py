from dotenv import load_dotenv
load_dotenv()
from graph.graph import app

print("Hello i am Stackular Chatbot")

result = app.invoke({
    "question": "who is the ceo and cto of the company"
})

print("\nAnswer:\n")
print(result["generation"])