import re
import inspect
from dotenv import load_dotenv

load_dotenv()

import ollama
from langsmith import traceable

MAX_ITERATIONS =10
MODEL='qwen3:1.7b'

@traceable(run_type='tool')
def get_product_price(product: str)->float:
    """Look up the price of a product in the catalog."""
    print("Executing get_product_price")
    prices={"laptop":1299.00,"headphones":149.58,"keyboard":89.50}
    return prices.get(product,0)

@traceable(run_type='tool')
def apply_discount(price:float,discount_tier:str)->float:
    """Apply a discount tier to a price and return the final price.
    Available tiers: bronze,silver,gold"""
    print("Executing discount")
    discount_percentage={"bronze":5,"silver":12,"gold":23}
    discount=discount_percentage.get(discount_tier,0)
    return round(price*(1-discount/100),2)

tools={
    "get_product_price":get_product_price,
    "apply_discount":apply_discount,
}

