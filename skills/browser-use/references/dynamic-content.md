# Dynamic Content & JavaScript

## Wait Strategies

### Built-in Wait Modes
When navigating, specify wait behavior:
```python
from browser_use.browser.events import NavigateToUrlEvent

event = NavigateToUrlEvent(
    url='https://example.com',
    wait_until='networkidle'  # Options below
)
```

| Mode | Description |
|------|-------------|
| `'commit'` | Navigation started |
| `'domcontentloaded'` | DOM ready (before images) |
| `'load'` | Full page load (default) |
| `'networkidle'` | No network activity |

### Wait for Time
```json
{"action": [{"wait": {"seconds": 3}}]}
```
Maximum: 30 seconds

### Wait for Element (via JavaScript)
```python
await page.evaluate('''
async () => {
    while (!document.querySelector('.loaded-content')) {
        await new Promise(r => setTimeout(r, 100));
    }
}
''')
```

## Handling SPAs (Single Page Applications)

### Automatic Detection
Browser-use monitors page readiness via:
1. `document.readyState` - 'loading', 'interactive', 'complete'
2. Performance API - Tracks pending network requests
3. Resource filtering - Ignores ads, analytics, stuck requests

### SPA Navigation Pattern
```python
task = """
1. Click on "Products" menu item
2. Wait for the product list to appear
3. Extract all product names
"""
```

## JavaScript Execution

### Page-Level Evaluation
```python
# Simple expression
title = await page.evaluate('() => document.title')

# With arguments
sum = await page.evaluate('(a, b) => a + b', 10, 20)

# Async operations
result = await page.evaluate('''
async () => {
    const response = await fetch('/api/data');
    return await response.json();
}
''')
```

**Important:** Must use arrow function format: `(...args) => { ... }`

### Element-Level Evaluation
```python
# 'this' is bound to the element
text = await element.evaluate('() => this.textContent')
value = await element.evaluate('() => this.value')

# Modify element
await element.evaluate('(color) => this.style.color = color', 'red')

# Get computed styles
styles = await element.evaluate('''
() => {
    const computed = window.getComputedStyle(this);
    return {
        display: computed.display,
        visibility: computed.visibility
    };
}
''')
```

### Agent Evaluate Action
```json
{
  "action": [{
    "evaluate": {
      "code": "(function(){try{return document.querySelector('#app').dataset.state}catch(e){return e.message}})()"
    }
  }]
}
```

Best practices for agent JS:
- Wrap in IIFE: `(function(){...})()`
- Include try-catch for safety
- Limit output size
- Use browser APIs only (no Node.js)

## Infinite Scroll

### Agent-Driven
```python
task = """
1. Scroll to the bottom of the page
2. Wait for new content to load
3. Repeat until no new content appears
4. Extract all loaded items
"""
```

### Programmatic
```python
async def scroll_to_load_all():
    previous_count = 0

    while True:
        # Scroll down
        await page.evaluate('window.scrollTo(0, document.body.scrollHeight)')
        await asyncio.sleep(1)

        # Count items
        current_count = await page.evaluate('''
            () => document.querySelectorAll('.item').length
        ''')

        if current_count == previous_count:
            break
        previous_count = current_count

    return await page.evaluate('''
        () => Array.from(document.querySelectorAll('.item'))
            .map(el => el.textContent)
    ''')
```

## Shadow DOM

### Automatic Handling
Enhanced DOM tree captures shadow roots:
```python
# Shadow DOM is automatically serialized
dom_tree = await browser_session.get_dom_tree()

# Shadow content appears as:
# <host-element>
#   <template shadowroot="open">
#     <shadow-content>...</shadow-content>
#   </template>
# </host-element>
```

### Query Shadow DOM
```python
await page.evaluate('''
() => {
    const host = document.querySelector('my-component');
    const shadow = host.shadowRoot;
    return shadow.querySelector('.inner-element').textContent;
}
''')
```

## iframes

### Cross-Origin iframes
Enable in profile:
```python
browser = Browser(
    profile=BrowserProfile(
        cross_origin_iframes=True,
        max_iframes=100,
        max_iframe_depth=5
    )
)
```

### iframe Limits
- `max_iframes=100` - Maximum documents to process
- `max_iframe_depth=5` - Maximum nesting depth
- Minimum size: 50x50 pixels (smaller ignored)

## Visibility Checking

### Automatic Visibility Calculation
Browser-use checks:
1. CSS: `display`, `visibility`, `opacity`
2. Viewport intersection (with 1000px buffer)
3. Parent frame visibility
4. Scroll position accounting

```python
# Element visibility flag
element.is_visible  # True if element is rendered and in viewport
```

## Complete Dynamic Page Example

```python
import asyncio
from browser_use import Agent, ChatBrowserUse

async def scrape_dynamic_page():
    llm = ChatBrowserUse(model='bu-2-0')

    task = """
    1. Go to https://spa-example.com
    2. Wait for the app to fully load (spinner disappears)
    3. Click "Load More" button
    4. Wait for new items to appear
    5. Scroll down to trigger infinite scroll
    6. Wait for additional items
    7. Extract all item titles and prices
    8. If there's a search autocomplete:
       - Type "laptop"
       - Wait for suggestions
       - Click the first suggestion
       - Extract search results
    """

    agent = Agent(
        task=task,
        llm=llm,
        use_vision=True,  # Helps with dynamic content
        max_actions_per_step=3
    )

    result = await agent.run(max_steps=30)
    print(result.final_result())

asyncio.run(scrape_dynamic_page())
```
