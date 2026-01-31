# Browser-Use Coding Skill for Claude Code

A [Claude Code](https://docs.anthropic.com/en/docs/claude-code) skill that helps you write browser automation code using the [browser-use](https://github.com/browser-use/browser-use) Python library.

## What This Does

When you're coding with Claude Code and need to:
- **Write a web scraper** - Get structured data from any website
- **Automate browser tasks** - Fill forms, click buttons, navigate pages
- **Handle authentication** - Login flows, session persistence, 2FA
- **Work with dynamic content** - SPAs, JavaScript-rendered pages, infinite scroll

This skill provides Claude with the patterns, API knowledge, and best practices to write correct browser-use code on the first try.

## Installation

### Option 1: Clone to Claude plugins directory

```bash
# Windows
git clone https://github.com/anthropics/browser-use-skill.git %USERPROFILE%\.claude\plugins\browser-use-skill

# macOS/Linux
git clone https://github.com/anthropics/browser-use-skill.git ~/.claude/plugins/browser-use-skill
```

### Option 2: Add as a plugin (coming soon)

```bash
claude plugins add browser-use-skill
```

## Usage

Just ask Claude Code to write browser automation:

```
> Write a scraper that extracts product names and prices from amazon.com search results

> Create a script that logs into my dashboard and downloads the weekly report

> Build an automation that fills out the contact form on example.com
```

Claude will use this skill to write correct browser-use code with proper patterns.

## What's Included

### Core Skill (`SKILL.md`)
- API quick reference
- Common coding patterns
- Error handling strategies
- Task writing guidelines
- Common mistakes to avoid

### Reference Documentation (`references/`)
| File | Contents |
|------|----------|
| `setup-configuration.md` | Installation, LLM providers, environment variables |
| `web-scraping.md` | Data extraction, Pydantic schemas, pagination |
| `authentication.md` | Cookies, sessions, login flows, 2FA |
| `dynamic-content.md` | SPAs, JavaScript execution, iframes |
| `error-handling.md` | Retries, fallback LLMs, debugging |
| `performance.md` | Headless mode, parallelism, optimization |
| `selectors.md` | Element selection, XPath, accessibility tree |
| `advanced.md` | Stealth, proxies, multi-tab, Docker |

### Working Examples (`examples/`)
- `basic_scraping.py` - Simple data extraction
- `auth_flow.py` - Login with session persistence
- `parallel_agents.py` - Concurrent execution

## Example Output

When you ask Claude to write a scraper, it generates code like:

```python
import asyncio
from pydantic import BaseModel, Field
from typing import List
from browser_use import Agent, ChatBrowserUse

class Product(BaseModel):
    name: str = Field(description="Product name")
    price: float = Field(description="Price in USD")
    url: str = Field(description="Product URL")

class ProductList(BaseModel):
    products: List[Product]

async def scrape_products():
    llm = ChatBrowserUse(model='bu-2-0')

    agent = Agent(
        task="""
        Go to amazon.com
        Search for 'wireless keyboard'
        Extract first 5 products with name, price, and URL
        """,
        llm=llm,
        output_model_schema=ProductList,
    )

    result = await agent.run()
    return result.get_structured_output(ProductList)

if __name__ == "__main__":
    products = asyncio.run(scrape_products())
    for p in products.products:
        print(f"{p.name}: ${p.price}")
```

## Requirements

- [Claude Code](https://docs.anthropic.com/en/docs/claude-code) CLI
- Python >= 3.11
- browser-use library (`pip install browser-use`)

## Keywords

browser automation, web scraping, Claude Code skill, browser-use, playwright, selenium alternative, LLM browser, AI web automation, python scraper, headless browser, form automation, data extraction

## License

MIT

## Contributing

Issues and PRs welcome. See the [browser-use repo](https://github.com/browser-use/browser-use) for the underlying library.
