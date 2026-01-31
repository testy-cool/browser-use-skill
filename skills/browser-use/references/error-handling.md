# Error Handling & Retries

## Exception Types

### LLM Exceptions
```python
from browser_use.llm.exceptions import (
    ModelError,           # Base exception
    ModelProviderError,   # Provider returned error (502, etc.)
    ModelRateLimitError   # Rate limit hit (429)
)
```

### Catching Errors
```python
try:
    result = await agent.run()
except ModelRateLimitError as e:
    print(f"Rate limited: {e.message}")
    print(f"Model: {e.model}")
    print(f"Status: {e.status_code}")  # 429
except ModelProviderError as e:
    print(f"Provider error: {e.message}")
    print(f"Status: {e.status_code}")  # 500, 502, etc.
```

## Retry Mechanisms

### LLM Retry with Exponential Backoff
Built into ChatBrowserUse and other LLM clients:
```python
llm = ChatBrowserUse(
    model='bu-2-0',
    max_retries=5,           # Retry up to 5 times
    retry_base_delay=1.0,    # Start with 1 second
    retry_max_delay=60.0,    # Cap at 60 seconds
)
```

**Retry Formula:**
```python
delay = min(base_delay * (2 ** attempt), max_delay)
jitter = random.uniform(0, delay * 0.1)
total_delay = delay + jitter
```

**Retryable Status Codes:**
- `429` - Rate limit
- `500` - Internal server error
- `502` - Bad gateway
- `503` - Service unavailable
- `504` - Gateway timeout

### Agent Action Retry
```python
# Built-in step retry
agent = Agent(
    task="...",
    llm=llm,
    max_failures=3,  # Retry failed steps up to 3 times
)
```

### History Replay with Retry
```python
# Replay recorded actions with error recovery
results = await agent.rerun_history(
    history=previous_history,
    max_retries=3,
    skip_failures=False,     # Stop on failure (or True to continue)
    delay_between_actions=2.0,
)
```

**Smart Retry Features:**
- Detects menu closures and reopens them
- Exponential backoff: 5s → 10s → 20s → 30s
- Redundant retry detection

## Fallback LLM

### Configuration
```python
primary_llm = ChatBrowserUse(model='bu-2-0')
fallback_llm = ChatOpenAI(model='gpt-4o')

agent = Agent(
    task="...",
    llm=primary_llm,
    fallback_llm=fallback_llm,  # Used on rate limit/errors
)
```

### When Fallback Triggers
- `ModelRateLimitError` (429)
- `ModelProviderError` with status: 401, 402, 500, 502, 503, 504

### Fallback Behavior
- Switches automatically on retryable error
- Logs the switch with reason
- Continues with fallback for rest of run
- Only one fallback (no chain)

## Timeout Handling

### LLM Call Timeout
```python
agent = Agent(
    task="...",
    llm=llm,
    llm_timeout=60,    # 60 seconds for LLM response
    step_timeout=180,  # 180 seconds for entire step
)
```

### Model-Specific Timeouts
Browser-use auto-configures based on model:
```python
# Internal logic:
if 'gemini' in model_name:
    timeout = 30  # Fast inference
elif 'o3' in model_name or 'o1' in model_name:
    timeout = 90  # Reasoning models need more time
else:
    timeout = 75  # Default
```

## Graceful Degradation

### Skip Failures Mode
```python
results = await agent.rerun_history(
    history=history,
    skip_failures=True,  # Continue even if steps fail
)

# Check for errors in results
for result in results:
    if result.error:
        print(f"Step failed: {result.error}")
```

### Partial Success Handling
```python
result = await agent.run()

# Check completion
if result.is_done and result.success:
    print("Fully successful")
elif result.is_done:
    print("Completed but with issues")
else:
    print("Did not complete")
```

## Error Patterns & Solutions

### "Could not find matching element"
```python
# Problem: Element index changed
# Solution 1: Use smart retry with menu reopening
# Solution 2: Increase wait time
agent = Agent(task="...", llm=llm)
# Task should include: "Wait for page to fully load before clicking"
```

### Rate Limit (429)
```python
# Solution 1: Configure fallback LLM
agent = Agent(llm=primary, fallback_llm=fallback)

# Solution 2: Increase retry delays
llm = ChatBrowserUse(
    retry_base_delay=2.0,
    retry_max_delay=120.0,
    max_retries=10
)
```

### Timeout Errors
```python
# Solution 1: Increase timeout
agent = Agent(llm_timeout=120, step_timeout=300)

# Solution 2: Simplify task
# Break into smaller, focused tasks

# Solution 3: Use flash mode (faster inference)
agent = Agent(flash_mode=True)
```

## Complete Error Handling Example

```python
import asyncio
from browser_use import Agent, ChatBrowserUse, ChatOpenAI
from browser_use.llm.exceptions import ModelRateLimitError, ModelProviderError

async def robust_scraping():
    primary_llm = ChatBrowserUse(
        model='bu-2-0',
        max_retries=5,
        retry_base_delay=1.0,
    )

    fallback_llm = ChatOpenAI(
        model='gpt-4o-mini',
        max_retries=3,
    )

    agent = Agent(
        task="Extract product data from example.com/products",
        llm=primary_llm,
        fallback_llm=fallback_llm,
        max_failures=3,
        llm_timeout=90,
        step_timeout=300,
        save_conversation_path='./debug.json',
    )

    try:
        result = await agent.run(max_steps=50)

        if result.is_done and result.success:
            return result.final_result()
        else:
            print(f"Task incomplete: {result.final_result()}")
            return None

    except TimeoutError:
        print("Operation timed out - try breaking into smaller tasks")
        return None

    except ModelRateLimitError as e:
        print(f"Both LLMs rate limited. Wait and retry later.")
        return None

    except ModelProviderError as e:
        print(f"Provider error ({e.status_code}): {e.message}")
        return None

    except Exception as e:
        print(f"Unexpected error: {type(e).__name__}: {e}")
        raise

asyncio.run(robust_scraping())
```
