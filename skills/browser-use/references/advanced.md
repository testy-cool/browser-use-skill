# Advanced Features

## Anti-Detection Techniques

### Disabled Chrome Features
Browser-use disables 27+ features to hide automation:
```python
# Auto-applied flags
'--disable-blink-features=AutomationControlled'  # Hides webdriver
'--disable-sync'                                  # No account tracking
'--disable-plugins'                               # Minimal fingerprint
```

### Disabled Components
- `AutomationControlled` - Hides automation
- `BackForwardCache` - Predictable navigation
- `CrashReporting` - No telemetry
- `HeavyAdPrivacyMitigations` - Faster loads
- `PrivacySandboxSettings4` - Less fingerprinting

### Custom User Agent
```python
browser = Browser(
    profile=BrowserProfile(
        user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) ...'
    )
)
```

### Cloud Stealth Mode
```python
# Maximum stealth via cloud browsers
browser = Browser(use_cloud=True)
# Provides: residential IPs, no webdriver detection
```

## Proxy Support

### Basic Proxy
```python
from browser_use import Browser, BrowserProfile, ProxySettings

browser = Browser(
    profile=BrowserProfile(
        proxy=ProxySettings(
            server='http://proxy.example.com:8080',
            bypass='localhost,127.0.0.1',
            username='user',
            password='pass',
        )
    )
)
```

### Proxy Types
```python
# HTTP
server='http://proxy:8080'

# HTTPS
server='https://proxy:8080'

# SOCKS5
server='socks5://proxy:1080'
```

### Cloud Proxy (Geo-targeting)
```python
browser = Browser(
    use_cloud=True,
    cloud_proxy_country_code='US'  # US, DE, FR, JP, AU, etc.
)
```

## Multi-Tab Handling

### Switch Tabs
```json
{"action": [{"switch_tab": {"target_id": "ABC123"}}]}
```

### Open New Tab
```json
{"action": [{"navigate": {"url": "https://example.com", "new_tab": true}}]}
```

### Close Tab
```json
{"action": [{"close_tab": {}}]}
```

### Tab Information
```python
# Get all tabs
tabs = await browser_session.get_tabs()
for tab in tabs:
    print(f"{tab.title}: {tab.url}")
```

### Parallel Agents (Same Browser)
```python
browser_session = BrowserSession(keep_alive=True)
await browser_session.start()

agents = [
    Agent(task="Search Google", browser_session=browser_session, llm=llm),
    Agent(task="Check Reddit", browser_session=browser_session, llm=llm),
]

results = await asyncio.gather(*[agent.run() for agent in agents])
```

## File Downloads

### Configure Downloads
```python
browser = Browser(
    profile=BrowserProfile(
        downloads_path='./downloads',
        accept_downloads=True,
        auto_download_pdfs=True,  # Auto-download PDFs
    )
)
```

### Download via Agent
```python
agent = Agent(
    task="Go to example.com/files and download the PDF",
    llm=llm,
    browser=browser
)
```

## File Uploads

### Via Agent
```python
task = """
1. Go to upload page
2. Click the file input
3. Upload /path/to/file.pdf
4. Submit the form
"""
```

### Custom Upload Action
```python
@tools.action('Upload file')
async def upload_file(
    index: int,
    path: str,
    browser_session: BrowserSession
) -> ActionResult:
    dom_element = await browser_session.get_dom_element_by_index(index)

    event = browser_session.event_bus.dispatch(
        UploadFileEvent(node=dom_element, file_path=path)
    )
    await event

    return ActionResult(extracted_content=f"Uploaded {path}")
```

## Browser Extensions

### Built-in Extensions
Browser-use auto-loads 3 extensions:

1. **uBlock Origin** - Ad blocking
2. **I still don't care about cookies** - Cookie banner handling
3. **ClearURLs** - URL tracking removal

### Disable Extensions
```python
browser = Browser(
    profile=BrowserProfile(
        enable_default_extensions=False
    )
)

# Or via environment
# BROWSER_USE_DISABLE_EXTENSIONS=1
```

## Storage State Management

### Export State
```python
await browser.export_storage_state('state.json')
```

### Load State
```python
browser = Browser(storage_state='state.json')
```

### Auto-Save (Watchdog)
```python
# Enabled by default - saves every 30 seconds
browser = Browser(storage_state='./cookies.json')
```

## Domain Filtering

### Allow List
```python
browser = Browser(
    profile=BrowserProfile(
        allowed_domains=['example.com', '*.example.com']
    )
)
```

### Block List
```python
browser = Browser(
    profile=BrowserProfile(
        prohibited_domains=['ads.example.com', 'tracking.example.com']
    )
)
```

## Video Recording

### Enable Recording
```python
from browser_use import ViewportSize

browser = Browser(
    profile=BrowserProfile(
        record_video_dir='./recordings',
        record_video_size=ViewportSize(width=1920, height=1080),
        record_video_framerate=30,
    )
)
```

### HAR Capture
```python
browser = Browser(
    profile=BrowserProfile(
        record_har_path='./trace.har',
        record_har_mode='full',      # 'full' or 'minimal'
        record_har_content='embed',  # 'embed' or 'omit'
    )
)
```

## Event System

### Key Events
```python
from browser_use.browser.events import (
    NavigateToUrlEvent,
    ClickElementEvent,
    TypeTextEvent,
    SaveStorageStateEvent,
    LoadStorageStateEvent,
)

# Dispatch event
browser_session.event_bus.dispatch(
    SaveStorageStateEvent(path='./cookies.json')
)
```

### Watchdog Chain
1. SecurityWatchdog → Domain enforcement
2. NavigationWatchdog → Page loads
3. DownloadsWatchdog → File downloads
4. DOMWatchdog → Content extraction
5. PopupsWatchdog → Dialog handling
6. StorageStateWatchdog → Cookie persistence

## Sandbox Mode

### Auto Memory Management
```python
from browser_use import sandbox

@sandbox()
async def my_task(browser):
    agent = Agent(
        task="Extract data from example.com",
        browser=browser,
        llm=llm
    )
    return await agent.run()

result = asyncio.run(my_task())
```

## Docker Optimization

### Auto-Applied Flags
When Docker detected:
```python
'--no-sandbox'
'--disable-dev-shm-usage'      # Critical for RAM
'--disable-gpu-sandbox'
'--no-zygote'
'--disable-site-isolation-trials'
```

### Docker Compose Example
```yaml
services:
  browser-agent:
    image: python:3.11
    environment:
      - BROWSER_USE_HEADLESS=true
      - BROWSER_USE_API_KEY=${BROWSER_USE_API_KEY}
    volumes:
      - ./output:/app/output
    shm_size: '2gb'  # Important for Chrome
```

## Best Practices Summary

| Feature | Best Practice |
|---------|---------------|
| **Stealth** | Use cloud browsers for sensitive sites |
| **Proxy** | Rotate IPs for large-scale scraping |
| **Tabs** | Use `keep_alive=True` for multiple tasks |
| **Downloads** | Set explicit `downloads_path` |
| **Extensions** | Keep enabled for ad/cookie blocking |
| **Docker** | Set `shm_size: '2gb'` in compose |
| **State** | Use `storage_state` for persistent auth |
| **Domains** | Whitelist only needed domains |
| **Recording** | Enable for debugging, disable in production |
