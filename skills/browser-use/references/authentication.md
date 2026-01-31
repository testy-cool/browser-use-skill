# Authentication & Sessions

## Cookie Management

### Export Cookies
```python
from browser_use import Browser

browser = Browser(
    user_data_dir='./browser_profile',
    executable_path='/path/to/chrome'
)

await browser.start()
# ... perform login ...

# Export to file (Playwright-compatible format)
await browser.export_storage_state('storage_state.json')
```

### Load Cookies
```python
browser = Browser(
    storage_state='storage_state.json'
)
```

### CDP Cookie Operations
```python
# Get all cookies
cookies = await browser_session._cdp_get_cookies()

# Set cookies
await browser_session._cdp_set_cookies([
    {
        'name': 'session',
        'value': 'xyz',
        'domain': '.example.com',
        'path': '/'
    }
])

# Clear all cookies
await browser_session._cdp_clear_cookies()
```

## Session Persistence

### User Data Directory
Persist entire browser profile (cookies, localStorage, cache):
```python
browser = Browser(
    user_data_dir='~/.browser-profiles/my-profile',
    profile_directory='Default'  # or 'Profile 1', etc.
)
```

### Storage State Watchdog
Auto-saves cookies every 30 seconds:
```python
# Enabled by default when storage_state is set
browser = Browser(
    storage_state='./cookies.json'  # Auto-saves here
)
```

## Login Handling

### Agent-Driven Login
```python
agent = Agent(
    task="""
    1. Go to https://example.com/login
    2. Enter username: myuser@email.com
    3. Enter password: mypassword123
    4. Click the login button
    5. Wait for dashboard to load
    """,
    llm=llm
)
await agent.run()
```

### Persistent Login (WhatsApp Example)
```python
from pathlib import Path

USER_DATA_DIR = Path.home() / '.config' / 'whatsapp' / 'browser_profile'
STORAGE_STATE = USER_DATA_DIR / 'storage_state.json'

browser = Browser(
    headless=False,  # Need to see QR code
    user_data_dir=str(USER_DATA_DIR),
    storage_state=str(STORAGE_STATE) if STORAGE_STATE.exists() else None
)

agent = Agent(
    task="""
    1. Navigate to https://web.whatsapp.com
    2. If QR code appears, tell user to scan it
    3. Wait for login to complete
    """,
    llm=llm,
    browser=browser
)
await agent.run()

# Cookies auto-saved for next run
```

### Two-Factor Authentication
```python
from browser_use import Tools, ActionResult

tools = Tools()

@tools.action('Get 2FA code from authenticator')
async def get_2fa_code() -> ActionResult:
    # Integrate with your 2FA provider
    import pyotp
    totp = pyotp.TOTP('YOUR_SECRET_KEY')
    code = totp.now()
    return ActionResult(extracted_content=code)

agent = Agent(
    task="Login to example.com with 2FA",
    llm=llm,
    tools=tools
)
```

## Proxy Authentication

### Basic Proxy Auth
```python
from browser_use import Browser, BrowserProfile, ProxySettings

browser = Browser(
    profile=BrowserProfile(
        proxy=ProxySettings(
            server='http://proxy.example.com:8080',
            username='proxy_user',
            password='proxy_pass'
        )
    )
)
```

### How It Works
- Browser-use registers `Fetch.onAuthRequired` CDP event
- Automatically responds with credentials when proxy challenges
- No manual intervention needed

## Best Practices

### 1. Separate Auth from Automation
```python
# First run: authenticate manually
browser = Browser(
    headless=False,
    user_data_dir='./profile',
    storage_state='./auth.json'
)
# Login manually, cookies auto-saved

# Subsequent runs: use saved auth
browser = Browser(
    headless=True,
    storage_state='./auth.json'
)
```

### 2. Don't Mix user_data_dir + storage_state
```python
# WARNING: storage_state overwrites user_data_dir cookies!
browser = Browser(
    user_data_dir='./profile',
    storage_state='./cookies.json'  # Will overwrite profile cookies!
)

# Use ONE or the OTHER:
browser = Browser(user_data_dir='./profile')  # Recommended
# OR
browser = Browser(storage_state='./cookies.json')
```

### 3. Handle Session Expiry
```python
agent = Agent(
    task="""
    1. Go to dashboard
    2. If redirected to login, re-authenticate
    3. Continue with task
    """,
    llm=llm
)
```

### 4. Secure Credential Handling
```python
import os

# Use environment variables
username = os.environ['SITE_USERNAME']
password = os.environ['SITE_PASSWORD']

task = f"""
Login with:
- Username: {username}
- Password: {password}
"""
```

## Complete Login Example

```python
import asyncio
from pathlib import Path
from browser_use import Agent, Browser, ChatBrowserUse

async def login_and_scrape():
    # Setup persistent browser
    profile_dir = Path('./browser_data')
    cookies_file = profile_dir / 'cookies.json'

    browser = Browser(
        headless=False,  # Show browser for first login
        user_data_dir=str(profile_dir),
        storage_state=str(cookies_file) if cookies_file.exists() else None
    )

    llm = ChatBrowserUse(model='bu-2-0')

    # Check if already logged in
    check_agent = Agent(
        task="Go to https://example.com/dashboard. Tell me if you see login page or dashboard.",
        llm=llm,
        browser=browser
    )
    result = await check_agent.run(max_steps=5)

    if "login" in result.final_result().lower():
        # Need to login
        login_agent = Agent(
            task="""
            Login with:
            - Email: user@example.com
            - Password: securepass123
            Click submit and wait for dashboard.
            """,
            llm=llm,
            browser=browser
        )
        await login_agent.run()

    # Now do the actual work
    work_agent = Agent(
        task="Extract all items from the dashboard",
        llm=llm,
        browser=browser
    )
    return await work_agent.run()

asyncio.run(login_and_scrape())
```
