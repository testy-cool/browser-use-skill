# Setup & Configuration

## Installation

### Requirements
- Python >= 3.11, < 4.0
- Chromium-based browser

### Install via uv (Recommended)
```bash
uv add browser-use
uv sync
```

### Install via pip
```bash
pip install browser-use
```

### Install Browser
```bash
uvx browser-use install
```

## Environment Variables

Create a `.env` file in your project root:

```bash
# Browser Use Cloud (for bu-* models)
BROWSER_USE_API_KEY=your_bu_api_key_here

# LLM Providers (optional - use one)
OPENAI_API_KEY=your_openai_key
ANTHROPIC_API_KEY=your_anthropic_key
GOOGLE_API_KEY=your_google_key
DEEPSEEK_API_KEY=your_deepseek_key
GROQ_API_KEY=your_groq_key

# Logging
BROWSER_USE_LOGGING_LEVEL=info          # debug, info, warning, error
BROWSER_USE_DEBUG_LOG_FILE=debug.log
CDP_LOGGING_LEVEL=WARNING

# Browser Settings
BROWSER_USE_HEADLESS=false
BROWSER_USE_EXECUTABLE_PATH=/path/to/chrome
BROWSER_USE_USER_DATA_DIR=./browser_data
BROWSER_USE_PROXY_SERVER=http://proxy:8080

# Telemetry
ANONYMIZED_TELEMETRY=true
```

## LLM Configuration

### ChatBrowserUse (Recommended for browser tasks)
```python
from browser_use import ChatBrowserUse

llm = ChatBrowserUse(
    model='bu-2-0',              # 'bu-1-0', 'bu-2-0', 'bu-latest'
    api_key='your-key',          # Or use BROWSER_USE_API_KEY env
    timeout=120.0,
    max_retries=5,
)
```

### ChatOpenAI
```python
from browser_use import ChatOpenAI

llm = ChatOpenAI(model='gpt-4o', api_key='your-key')
```

### ChatAnthropic
```python
from browser_use import ChatAnthropic

llm = ChatAnthropic(model='claude-sonnet-4-20250514', api_key='your-key')
```

### ChatGoogle
```python
from browser_use import ChatGoogle

llm = ChatGoogle(model='gemini-2.0-flash', api_key='your-key')
```

## Browser Configuration

### Basic Browser Setup
```python
from browser_use import Browser, BrowserProfile

browser = Browser(
    headless=False,                    # Show browser window
    user_data_dir='./browser_data',    # Persist profile/cookies
    executable_path='/path/to/chrome', # Custom Chrome path
)
```

### Cloud Browser
```python
browser = Browser(
    use_cloud=True,
    cloud_proxy_country_code='US',     # Proxy location
)
```

### Full BrowserProfile Options
```python
from browser_use import BrowserProfile, ProxySettings

profile = BrowserProfile(
    # Display
    headless=True,

    # Proxy
    proxy=ProxySettings(
        server='http://proxy:8080',
        username='user',
        password='pass',
    ),

    # Security
    ignore_https_errors=False,

    # User Agent
    user_agent='Custom User Agent',

    # Viewport
    viewport={'width': 1920, 'height': 1080},

    # Downloads
    downloads_path='./downloads',
    accept_downloads=True,

    # Performance
    max_iframes=100,
    max_iframe_depth=5,
)

browser = Browser(profile=profile)
```

## Agent Configuration

```python
agent = Agent(
    task='Your task description',
    llm=llm,
    browser=browser,

    # Behavior
    use_vision=True,              # Use screenshots
    use_thinking=True,            # Enable LLM reasoning
    max_failures=3,               # Retry limit
    max_actions_per_step=3,       # Actions per LLM response

    # Prompts
    extend_system_message='Custom rules...',

    # Output
    save_conversation_path='./conversation.json',
    calculate_cost=True,

    # Timeouts
    llm_timeout=60,               # LLM call timeout (seconds)
    step_timeout=180,             # Step timeout (seconds)
)
```

## CLI Tool

Browser-use includes a CLI for quick operations:

```bash
# Navigation
browser-use open https://example.com
browser-use state                      # See clickable elements
browser-use click 5                    # Click element by index
browser-use type "Hello"               # Type text
browser-use screenshot page.png        # Take screenshot
browser-use close                      # Close browser

# Aliases: browser-use, browseruse, bu, browser
```

## Deployment Options

### Local
```python
browser = Browser(headless=True)
```

### Cloud
```python
browser = Browser(use_cloud=True)
```

### Sandbox (Auto Memory Management)
```python
from browser_use import sandbox

@sandbox()
async def my_task(browser):
    agent = Agent(task="...", browser=browser, llm=llm)
    await agent.run()

asyncio.run(my_task())
```

### Docker
Browser-use auto-detects Docker and applies optimized flags:
- `--no-sandbox`
- `--disable-dev-shm-usage`
- `--disable-gpu-sandbox`
