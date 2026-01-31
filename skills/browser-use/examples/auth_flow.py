"""Authentication flow with session persistence."""
import asyncio
from pathlib import Path
from browser_use import Agent, Browser, ChatBrowserUse


async def login_with_persistence():
    """Login once, persist session for future runs."""
    profile_dir = Path('./browser_data')
    cookies_file = profile_dir / 'cookies.json'

    # Create browser with persistent storage
    browser = Browser(
        headless=False,  # Show browser for first login
        user_data_dir=str(profile_dir),
        storage_state=str(cookies_file) if cookies_file.exists() else None,
    )

    llm = ChatBrowserUse(model='bu-2-0')

    # Check if already logged in
    check_agent = Agent(
        task="Go to https://example.com/dashboard. Tell me if you see login page or dashboard.",
        llm=llm,
        browser=browser,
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
            browser=browser,
        )
        await login_agent.run()

    # Now do the actual work
    work_agent = Agent(
        task="Extract all items from the dashboard",
        llm=llm,
        browser=browser,
    )
    return await work_agent.run()


async def login_with_2fa():
    """Login with two-factor authentication."""
    from browser_use import Tools, ActionResult
    import pyotp

    tools = Tools()

    @tools.action('Get 2FA code from authenticator')
    async def get_2fa_code() -> ActionResult:
        totp = pyotp.TOTP('YOUR_SECRET_KEY')
        code = totp.now()
        return ActionResult(extracted_content=code)

    llm = ChatBrowserUse(model='bu-2-0')

    agent = Agent(
        task="""
        1. Go to https://example.com/login
        2. Enter username and password
        3. When asked for 2FA code, get it using the tool
        4. Complete login
        """,
        llm=llm,
        tools=tools,
    )

    return await agent.run()


if __name__ == "__main__":
    asyncio.run(login_with_persistence())
