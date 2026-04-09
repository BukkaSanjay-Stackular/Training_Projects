from dotenv import load_dotenv
load_dotenv()
from langsmith import traceable
from langchain.chat_models import init_chat_model
from langchain.tools import tool
from langchain_core.messages import HumanMessage,SystemMessage,ToolMessage

MAX_ITERATIONS=10
MODEL="qwen3:1.7b"


@tool
def get_product_price(product: str)-> float:
    """Look up the price of the product in the catalog."""
    print("Executing the get_[roduct_price]")
    prices={"laptop":1229.00,"headphones":149.00,"keyboard": 89.50}
    return prices.get(product,0)


@tool
def apply_discount(price: float,discount_tier:str)-> float:
    """Apply a discount tier to a price and return the final price.
    Available tiers: bronze,silver,gold"""
    print("executing applu discount function")
    discount_percentages={"bronze":5,"silver": 12,"gold":23}
    discount=discount_percentages.get(discount_tier,0)
    return round(price*(1-discount/100),2)




@traceable (name="Langchain Agent Loop")
def run_agent(question:str):
    tools=[get_product_price,apply_discount]
    tool_dict={t.name:t for t in tools}
    llm=init_chat_model(f"ollama:{MODEL}",temperature=0)
    llm_with_tools=llm.bind_tools(tools)
    messages=[
        SystemMessage(
            content=(
                "You are a helpful shopping assistant."
                "you have access to a product catalog tool"
                "and a discount tool.\n\n"
                "STRICT RULES -you must follow these exacty:\n"
                "1.Never guess or assume any product price."
                "you must call get_discount after you have recieved"
                "a price from get_product_prices.pass the exact price"
                "returened by get_product_price-do NOT pass a made-up number.\n"
            )
        )
    ]
    for interation in range(1,MAX_ITERATIONS + 1):
        ai_message=llm_with_tools.invoke(messages)
        tool_calls=ai_message.tool_calls

        if not tool_calls:
            print(f"\n final answer{ai_message.content}")
            return ai_message.content


if __name__=="__main__":
    print("Hello Langchain Agent")
    result=run_agent("What is the price of the laptop after applying a gold discount?")



