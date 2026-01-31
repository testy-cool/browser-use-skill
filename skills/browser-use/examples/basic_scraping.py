"""Basic web scraping with browser-use."""
import asyncio
from pydantic import BaseModel, Field
from typing import List
from browser_use import Agent, ChatBrowserUse


class Product(BaseModel):
    """Product data model."""
    name: str = Field(description="Product name")
    price: float = Field(description="Product price")
    url: str = Field(description="Product URL")


class ProductList(BaseModel):
    """List of products."""
    products: List[Product]


async def scrape_products():
    """Scrape products with structured output."""
    llm = ChatBrowserUse(model='bu-2-0')

    agent = Agent(
        task="""
        Go to https://quotes.toscrape.com/
        Extract the first 5 quotes with:
        - Quote text
        - Author name
        - Tags
        """,
        llm=llm,
    )

    result = await agent.run(max_steps=10)
    print(result.final_result())


async def scrape_with_schema():
    """Scrape with Pydantic schema for typed output."""
    llm = ChatBrowserUse(model='bu-2-0')

    agent = Agent(
        task="Extract all products from the page",
        llm=llm,
        output_model_schema=ProductList,
    )

    result = await agent.run(max_steps=15)
    products = result.get_structured_output(ProductList)

    for product in products.products:
        print(f"{product.name}: ${product.price}")


if __name__ == "__main__":
    asyncio.run(scrape_products())
