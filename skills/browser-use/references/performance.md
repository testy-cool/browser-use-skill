# Performance Optimization

## Headless Mode

### Enable Headless
```python
from browser_use import Browser, BrowserProfile

browser = Browser(
    profile=BrowserProfile(headless=True)
)

# Or via environment
# BROWSER_USE_HEADLESS=true
```

### Benefits
- 30-50% less memory
- Faster startup
- No UI rendering overhead
- Better for cloud/containers

## Resource Blocking

### Chrome Optimization Flags
Browser-use auto-applies these:
```python
CHROME_DEFAULT_ARGS = [
    '--disable-background-networking',
    '--disable-background-timer-throttling',
    '--disable-component-update',
    '--disable-sync',
    '--metrics-recording-only',
    '--disable-extensions-http-throttling',
    # ... 20+ more optimizations
]
```

### Docker-Specific Flags
Auto-applied when Docker detected:
```python
CHROME_DOCKER_ARGS = [
    '--no-sandbox',
    '--disable-dev-shm-usage',      # Critical for Docker RAM
    '--disable-gpu-sandbox',
    '--no-zygote',
    '--disable-site-isolation-trials',  # 10-16% RAM savings
]
```

## Parallel Execution

### Multiple Agents in Same Browser
```python
browser_session = BrowserSession(keep_alive=True)
await browser_session.start()

agents = [
    Agent(task="Task 1", browser_session=browser_session, llm=llm),
    Agent(task="Task 2", browser_session=browser_session, llm=llm),
    Agent(task="Task 3", browser_session=browser_session, llm=llm),
]

# Run concurrently
results = await asyncio.gather(*[agent.run() for agent in agents])
```

### Multiple Browser Sessions
```python
async def run_task(task):
    browser = Browser(headless=True)
    agent = Agent(task=task, browser=browser, llm=llm)
    return await agent.run()

tasks = ["Task 1", "Task 2", "Task 3"]
results = await asyncio.gather(*[run_task(t) for t in tasks])
```

## Memory Management

### iframe Limits
```python
browser = Browser(
    profile=BrowserProfile(
        max_iframes=50,          # Default: 100
        max_iframe_depth=3,      # Default: 5
        cross_origin_iframes=False,  # Disable if not needed
    )
)
```

### Memory Impact
| Setting | Impact |
|---------|--------|
| `max_iframes=50` | 50% memory reduction |
| `max_iframe_depth=3` | Prevents explosion |
| `cross_origin_iframes=False` | 20-30% faster |

## Page Load Optimization

### Configurable Wait Times
```python
browser = Browser(
    profile=BrowserProfile(
        minimum_wait_page_load_time=0.25,       # Min wait before capture
        wait_for_network_idle_page_load_time=0.5,  # Network idle wait
        wait_between_actions=0.1,               # Between actions
    )
)
```

### Fast Page Loads
For speed-critical scenarios:
```python
profile = BrowserProfile(
    minimum_wait_page_load_time=0.1,
    wait_for_network_idle_page_load_time=0.2,
    wait_between_actions=0.05,
)
```

### Reliable Page Loads
For dynamic content:
```python
profile = BrowserProfile(
    minimum_wait_page_load_time=0.5,
    wait_for_network_idle_page_load_time=2.0,
    wait_between_actions=0.3,
)
```

## LLM Optimization

### Flash Mode (No Thinking)
```python
agent = Agent(
    task="...",
    llm=llm,
    flash_mode=True,  # Faster, no extended reasoning
)
```

### Model Selection
| Model | Speed | Cost | Use Case |
|-------|-------|------|----------|
| `bu-2-0` | Fast | Low | General automation |
| `gpt-4o-mini` | Fast | Low | Simple tasks |
| `claude-sonnet-4` | Medium | Medium | Complex reasoning |
| `claude-opus-4` | Slow | High | Difficult tasks |

### Screenshot Size
```python
agent = Agent(
    llm=llm,
    llm_screenshot_size=(1400, 850),  # Smaller = fewer tokens
)
```

## Complete Performance Profile

```python
from browser_use import Agent, Browser, BrowserProfile, ChatBrowserUse

async def high_performance_scraping():
    # Optimized browser
    browser = Browser(
        profile=BrowserProfile(
            # Headless
            headless=True,

            # Memory limits
            max_iframes=30,
            max_iframe_depth=2,
            cross_origin_iframes=False,

            # Fast page loads
            minimum_wait_page_load_time=0.15,
            wait_for_network_idle_page_load_time=0.3,
            wait_between_actions=0.05,

            # Disable visual features
            highlight_elements=False,
        )
    )

    # Fast LLM
    llm = ChatBrowserUse(
        model='bu-2-0',
        timeout=30.0,
    )

    # Optimized agent
    agent = Agent(
        task="Extract headlines from news.ycombinator.com",
        llm=llm,
        browser=browser,
        flash_mode=True,              # No extended thinking
        use_vision=False,             # Text-only (faster)
        max_actions_per_step=5,       # Batch actions
        llm_screenshot_size=(800, 600),  # Smaller screenshots
    )

    return await agent.run(max_steps=10)
```

## Performance Tradeoffs

| Optimization | Benefit | Tradeoff |
|--------------|---------|----------|
| Headless | 30-50% less RAM | No visual debugging |
| `max_iframes=30` | Less memory | Can't process 30+ iframes |
| `cross_origin=False` | 20-30% faster | No cross-origin content |
| `flash_mode=True` | Faster inference | Less reasoning |
| `use_vision=False` | Fewer tokens | Can't see visual layout |
| Small screenshots | Fewer tokens | Less detail |
| Fast wait times | Quicker captures | May miss dynamic content |
