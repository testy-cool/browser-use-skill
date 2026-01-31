---
name: browser-use
description: This skill should be used when the user asks to "write browser automation code", "create a scraper", "automate a website", "build a browser-use script", "code with browser-use", "write an agent", or mentions building automation with the browser-use Python library. Provides coding patterns, API usage, and implementation guidance.
version: 1.0.0
---

# Browser-Use Development Skill

Guidance for writing browser automation code using the browser-use Python library.

## When to Use This Skill

Apply this skill when writing code that:
- Automates browser interactions (navigation, clicking, form filling)
- Scrapes/extracts data from websites
- Handles authentication and sessions
- Works with dynamic content (SPAs, JavaScript-rendered pages)

## Core API

### Minimal Working Example

```python
import asyncio
from browser_use import Agent, ChatBrowserUse

async def main():
    llm = ChatBrowserUse(model='bu-2-0')
    agent = Agent(task="Go to example.com and get the heading", llm=llm)
    result = await agent.run()
    print(result.final_result())

asyncio.run(main())
```

### Key Classes

| Class | Purpose | Required |
|-------|---------|----------|
| `Agent` | Executes natural language tasks | Yes |
| `ChatBrowserUse` | LLM for browser tasks | Yes (or other LLM) |
| `Browser` | Browser configuration | Optional |
| `BrowserProfile` | Detailed browser settings | Optional |
| `Tools` | Custom actions | Optional |

## Writing Effective Tasks

### Good Task Descriptions

```python
# Specific, step-by-step
task = """
1. Go to https://news.ycombinator.com
2. Find the top 5 article titles
3. For each, extract: title, URL, points
4. Return as JSON
"""

# Clear success criteria
task = "Search Amazon for 'wireless mouse', filter by 4+ stars, extract first 3 products with name and price"
```

### Bad Task Descriptions

```python
# Too vague
task = "Get stuff from the website"

# No clear end state
task = "Browse around and find something interesting"
```

## Structured Output Pattern

Always use Pydantic models for data extraction:

```python
from pydantic import BaseModel, Field
from typing import List

class Product(BaseModel):
    name: str = Field(description="Product name")
    price: float = Field(description="Price in USD")
    url: str = Field(description="Product page URL")

class ProductList(BaseModel):
    products: List[Product]

agent = Agent(
    task="Extract products from the page",
    llm=llm,
    output_model_schema=ProductList  # Enforces structure
)
result = await agent.run()
data = result.get_structured_output(ProductList)  # Typed!
```

## Browser Configuration Pattern

```python
from browser_use import Browser, BrowserProfile, ProxySettings

browser = Browser(
    profile=BrowserProfile(
        headless=True,                    # No UI (faster)
        proxy=ProxySettings(              # Optional proxy
            server='http://proxy:8080',
            username='user',
            password='pass',
        ),
        downloads_path='./downloads',     # For file downloads
        storage_state='./cookies.json',   # Persist auth
    )
)

agent = Agent(task="...", llm=llm, browser=browser)
```

## Custom Actions Pattern

Extend agent capabilities with custom tools:

```python
from browser_use import Tools, ActionResult

tools = Tools()

@tools.action('Fetch verification code from email')
async def get_email_code() -> ActionResult:
    # Your logic here
    code = fetch_from_email_api()
    return ActionResult(extracted_content=code)

@tools.action('Save data to database')
async def save_to_db(data: str) -> ActionResult:
    db.insert(json.loads(data))
    return ActionResult(extracted_content="Saved successfully")

agent = Agent(task="Login and save profile data", llm=llm, tools=tools)
```

## Session Persistence Pattern

```python
from pathlib import Path

cookies = Path('./cookies.json')

# First run: login and save
browser = Browser(storage_state=str(cookies) if cookies.exists() else None)
agent = Agent(task="Login to site.com with user/pass", llm=llm, browser=browser)
await agent.run()
# Cookies auto-saved

# Later runs: reuse session
browser = Browser(storage_state='./cookies.json')
agent = Agent(task="Go to dashboard and extract data", llm=llm, browser=browser)
```

## Error Handling Pattern

```python
from browser_use.llm.exceptions import ModelRateLimitError, ModelProviderError

primary = ChatBrowserUse(model='bu-2-0', max_retries=5)
fallback = ChatOpenAI(model='gpt-4o-mini')

agent = Agent(
    task="...",
    llm=primary,
    fallback_llm=fallback,  # Auto-switches on failure
    max_failures=3,
    llm_timeout=90,
)

try:
    result = await agent.run(max_steps=30)
except ModelRateLimitError:
    print("Rate limited, try later")
except TimeoutError:
    print("Task too complex, break into smaller steps")
```

## Parallel Execution Pattern

```python
from browser_use import BrowserSession

# Shared browser, multiple agents
session = BrowserSession(keep_alive=True)
await session.start()

agents = [
    Agent(task="Task 1", browser_session=session, llm=llm),
    Agent(task="Task 2", browser_session=session, llm=llm),
]
results = await asyncio.gather(*[a.run() for a in agents])
```

## Common Mistakes

### 1. Forgetting async/await
```python
# WRONG
result = agent.run()

# CORRECT
result = await agent.run()
```

### 2. Not using structured output for data
```python
# WRONG - unstructured text, hard to parse
result.final_result()  # "Found products: iPhone $999, Galaxy $899..."

# CORRECT - typed data
result.get_structured_output(ProductList)  # [Product(...), ...]
```

### 3. Hardcoding credentials
```python
# WRONG
task = "Login with password abc123"

# CORRECT
import os
task = f"Login with password {os.environ['SITE_PASSWORD']}"
```

### 4. Not handling dynamic content
```python
# WRONG - assumes instant load
task = "Click button and extract results"

# CORRECT - explicit waits
task = "Click button, wait for results to load, then extract"
```

## Agent Configuration Options

```python
agent = Agent(
    task="...",
    llm=llm,

    # Behavior
    use_vision=True,           # Screenshot analysis (default: True)
    flash_mode=False,          # Faster, less reasoning
    max_actions_per_step=3,    # Actions per LLM call
    max_failures=3,            # Retries per step

    # Output
    output_model_schema=MyModel,  # Structured extraction
    save_conversation_path='./debug.json',

    # Timeouts
    llm_timeout=60,            # LLM response timeout
    step_timeout=180,          # Full step timeout
)

result = await agent.run(max_steps=50)
```

## Code Templates

### Basic Scraper
```python
async def scrape_site(url: str, extract_prompt: str):
    agent = Agent(
        task=f"Go to {url}. {extract_prompt}",
        llm=ChatBrowserUse(model='bu-2-0'),
    )
    return await agent.run()
```

### Authenticated Scraper
```python
async def auth_scrape(login_url: str, credentials: dict, scrape_task: str):
    browser = Browser(storage_state='./session.json')

    # Login if needed
    login_agent = Agent(
        task=f"Go to {login_url}, login with {credentials['user']}/{credentials['pass']}",
        llm=llm, browser=browser
    )
    await login_agent.run()

    # Scrape
    work_agent = Agent(task=scrape_task, llm=llm, browser=browser)
    return await work_agent.run()
```

### Form Automation
```python
async def fill_form(url: str, form_data: dict):
    fields = "\n".join(f"- {k}: {v}" for k, v in form_data.items())
    agent = Agent(
        task=f"""
        Go to {url}
        Fill the form with:
        {fields}
        Submit and confirm success
        """,
        llm=llm
    )
    return await agent.run()
```

## Additional Resources

For detailed API documentation and advanced patterns:

- **`references/setup-configuration.md`** - Installation, LLM providers, env vars
- **`references/web-scraping.md`** - Extraction patterns, pagination, Code-Use mode
- **`references/authentication.md`** - Cookies, sessions, 2FA handling
- **`references/dynamic-content.md`** - SPAs, JavaScript, iframes, Shadow DOM
- **`references/error-handling.md`** - Retries, fallbacks, debugging
- **`references/performance.md`** - Headless, parallelism, optimization
- **`references/selectors.md`** - Index system, XPath, element interaction
- **`references/advanced.md`** - Stealth, proxies, multi-tab, Docker

## Example Files

Working implementations in `examples/`:
- **`basic_scraping.py`** - Simple extraction with Pydantic
- **`auth_flow.py`** - Login with session persistence
- **`parallel_agents.py`** - Concurrent execution patterns
