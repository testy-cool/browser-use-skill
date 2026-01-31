# Web Scraping & Data Extraction

## Basic Extraction

### Natural Language Extraction
```python
from browser_use import Agent, ChatBrowserUse

agent = Agent(
    task="""
    Go to https://quotes.toscrape.com/ and extract:
    - First 5 quotes
    - Author of each quote
    - Tags for each quote
    Present as a structured list.
    """,
    llm=ChatBrowserUse(model='bu-2-0')
)
result = await agent.run()
print(result.final_result())
```

### Extract Action
The agent uses the `extract` action for focused extraction:
```json
{
  "action": [{
    "extract": {
      "query": "Extract all product names and prices",
      "extract_links": true
    }
  }]
}
```

## Structured Output (Pydantic Models)

### Define Schema
```python
from pydantic import BaseModel, Field
from typing import List

class Quote(BaseModel):
    text: str = Field(description="The quote text")
    author: str = Field(description="Author name")
    tags: List[str] = Field(description="Associated tags")

class QuoteList(BaseModel):
    quotes: List[Quote]
```

### Use with Agent
```python
agent = Agent(
    task="Extract all quotes from https://quotes.toscrape.com/",
    llm=llm,
    output_model_schema=QuoteList
)
result = await agent.run()

# Access structured data
quotes = result.get_structured_output(QuoteList)
for quote in quotes.quotes:
    print(f"{quote.text} - {quote.author}")
```

## Pagination Handling

### Automatic Detection
Browser-use detects pagination buttons:
```python
browser_state = await browser_session.get_state()
pagination = browser_state.pagination_buttons

for btn in pagination:
    print(f"{btn.button_type}: {btn.text} (index: {btn.backend_node_id})")
# Output: next: "Next >" (index: 12345)
```

### Agent-Driven Pagination
```python
task = """
Extract ALL products from the catalog:
1. Extract products on current page
2. If there's a "Next" button, click it
3. Repeat until no more pages
4. Return complete list of all products
"""

agent = Agent(task=task, llm=llm, max_actions_per_step=5)
```

## Code-Use Mode (Advanced Scraping)

For complex multi-page scraping:

```python
from browser_use.code_use import CodeAgent

agent = CodeAgent(
    task="""
    Go to https://www.flipkart.com
    Navigate to Electronics > Mobiles
    Extract first 50 products with:
    - Product name
    - Price
    - Rating
    - Product URL
    Handle pagination to collect from multiple pages.
    Save results to products.json
    """,
    max_steps=30,
)

session = await agent.run()
```

### Code-Use Namespace
Available functions in code-use environment:
```python
# Navigation
await navigate(url)
await click(index)
await input(index, text, clear=True)
await scroll(down=True, pages=1)

# Data Extraction
html = await get_full_html()
text = await get_page_text()
dom_state = await get_dom_state()

# JavaScript
result = await evaluate('document.title')

# File Operations
with open('products.json', 'w') as f:
    json.dump(products, f)
```

## Link Extraction

### Extract All Links
```python
links = await page.evaluate('''
() => Array.from(document.querySelectorAll('a'))
    .map(a => ({href: a.href, text: a.textContent.trim()}))
''')
```

### Filter by Pattern
```python
product_links = await page.evaluate('''
() => Array.from(document.querySelectorAll('a[href*="/product/"]'))
    .map(a => a.href)
''')
```

## Real-World Example: News Extraction

```python
from pydantic import BaseModel
from typing import List, Literal

class NewsArticle(BaseModel):
    title: str
    url: str
    posting_time: str
    short_summary: str
    sentiment: Literal['positive', 'neutral', 'negative']

class NewsResponse(BaseModel):
    articles: List[NewsArticle]
    source: str

async def extract_news(site_url: str):
    agent = Agent(
        task=f"""
        Go to {site_url}
        Find the top 5 news articles
        For each article:
        - Click to open full article
        - Extract title, URL, posting time
        - Write a short summary
        - Determine sentiment
        - Go back and continue to next article
        """,
        llm=ChatBrowserUse(model='bu-2-0'),
        output_model_schema=NewsResponse
    )

    result = await agent.run(max_steps=50)
    return result.get_structured_output(NewsResponse)

news = await extract_news('https://news.ycombinator.com')
```

## Performance Tips

1. **Use `extract_links=False`** when links aren't needed (saves tokens)
2. **Set `start_from_char`** for resumable extraction on large pages
3. **Use structured output** for type-safe, validated data
4. **Limit DOM depth** via `max_iframe_depth` for complex pages
5. **Use headless mode** for faster page loads
