"""Parallel agent execution for concurrent scraping."""
import asyncio
from browser_use import Agent, Browser, BrowserSession, ChatBrowserUse


async def parallel_in_same_browser():
    """Run multiple agents in the same browser (shared tabs)."""
    browser_session = BrowserSession(keep_alive=True)
    await browser_session.start()

    llm = ChatBrowserUse(model='bu-2-0')

    agents = [
        Agent(
            task="Search Google for 'python tutorial' and get first result title",
            browser_session=browser_session,
            llm=llm,
        ),
        Agent(
            task="Search Google for 'rust tutorial' and get first result title",
            browser_session=browser_session,
            llm=llm,
        ),
        Agent(
            task="Search Google for 'go tutorial' and get first result title",
            browser_session=browser_session,
            llm=llm,
        ),
    ]

    results = await asyncio.gather(*[agent.run() for agent in agents])

    for i, result in enumerate(results):
        print(f"Agent {i+1}: {result.final_result()}")


async def parallel_separate_browsers():
    """Run agents in separate browsers (full isolation)."""
    llm = ChatBrowserUse(model='bu-2-0')

    async def run_task(task: str):
        browser = Browser(headless=True)
        agent = Agent(task=task, browser=browser, llm=llm)
        return await agent.run()

    tasks = [
        "Go to news.ycombinator.com and get the top headline",
        "Go to reddit.com/r/programming and get the top post title",
        "Go to dev.to and get the top article title",
    ]

    results = await asyncio.gather(*[run_task(t) for t in tasks])

    for task, result in zip(tasks, results):
        print(f"Task: {task[:50]}...")
        print(f"Result: {result.final_result()}\n")


async def parallel_with_rate_limit():
    """Parallel execution with concurrency limit."""
    llm = ChatBrowserUse(model='bu-2-0')
    semaphore = asyncio.Semaphore(3)  # Max 3 concurrent

    async def limited_task(url: str):
        async with semaphore:
            browser = Browser(headless=True)
            agent = Agent(
                task=f"Go to {url} and extract the page title",
                browser=browser,
                llm=llm,
            )
            return await agent.run()

    urls = [
        "https://example.com",
        "https://python.org",
        "https://rust-lang.org",
        "https://golang.org",
        "https://nodejs.org",
    ]

    results = await asyncio.gather(*[limited_task(url) for url in urls])

    for url, result in zip(urls, results):
        print(f"{url}: {result.final_result()}")


if __name__ == "__main__":
    asyncio.run(parallel_in_same_browser())
