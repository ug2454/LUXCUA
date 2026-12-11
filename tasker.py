import asyncio
import os
import subprocess
from pathlib import Path
from typing import Any, Dict, List


def load_env_file(path: str = ".env") -> None:
    """Populate os.environ with values from a dotenv-style file."""
    env_path = Path(path)
    if not env_path.exists():
        return

    for line in env_path.read_text().splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or "=" not in stripped:
            continue
        key, value = stripped.split("=", 1)
        os.environ.setdefault(key, value.strip().strip("'").strip('"'))


def launch_chrome() -> None:
    """Start Google Chrome so the agent can take control."""
    try:
        subprocess.Popen(["open", "-a", "Google Chrome"])
    except Exception:
        pass


SCENARIOS: List[Dict[str, Any]] = [
    {
        "name": "Amazon iPhone 15 PDP",
        "task": "Search Amazon for iPhone 15 and open the first organic result",
        "instruction": "Search Amazon for iPhone 15 and open the first organic result",
        "todos": [
            "Open https://www.amazon.com/ in a desktop browser",
            "If a 'Continue shopping' or similar modal appears, dismiss it by clicking the appropriate button",
            "Locate the search input in the header, type 'iphone 15', and submit the search (Enter or search icon)",
            "Verify the results page loads and shows a grid/list of products",
            "Click the first organic (non-sponsored) search result",
            "Confirm the product detail page loads: the product title contains 'iPhone 15' and the breadcrumb reads 'Cell Phones & Accessories › Cell Phones'",
        ],
    },
    {
        "name": "Amazon AirPods PDP",
        "task": "Search Amazon for AirPods Pro and open the first organic result",
        "instruction": "Search Amazon for AirPods Pro and open the first organic result",
        "todos": [
            "Go to https://www.amazon.com/ in the browser",
            "Dismiss any location or continue shopping modal so the page is interactive",
            "Enter 'airpods pro' into the search box at the top and submit the search",
            "Confirm a results grid appears and shows product tiles",
            "Click the first organic product result, skipping any section labeled 'Sponsored' if necessary",
            "On the product detail page, verify the title includes 'AirPods Pro'",
        ],
    },
    {
        "name": "Best Buy MacBook Air PDP",
        "task": "Use BestBuy to open the first MacBook Air listing",
        "instruction": "Use BestBuy to open the first MacBook Air listing",
        "todos": [
            "Navigate to https://www.bestbuy.com/",
            "Close any popups (country selector, sign-in prompt, etc.) so the search bar is clickable",
            "Locate the search input, type 'macbook air m2', and submit the search",
            "Confirm the results page loads with a product grid or list",
            "Click the first available MacBook Air product card",
            "Verify the product detail page title contains 'MacBook Air'",
        ],
    },
]


# Captures the screenshot from your local computer
from oagi import AsyncScreenshotMaker

# Controls your local keyboard and mouse based on the model predicted actions
from oagi import AsyncPyautoguiActionHandler
from oagi import TaskerAgent


async def run_scenario(
    scenario: Dict[str, Any],
    action_handler: AsyncPyautoguiActionHandler,
    image_provider: AsyncScreenshotMaker,
) -> None:
    """Execute a single scenario with its own TaskerAgent."""
    agent = TaskerAgent(model="lux-actor-1")
    agent.set_task(task=scenario["task"], todos=scenario["todos"])
    await agent.execute(
        instruction=scenario["instruction"],
        action_handler=action_handler,
        image_provider=image_provider,
    )


async def main():
    load_env_file()
    launch_chrome()

    action_handler = AsyncPyautoguiActionHandler()
    image_provider = AsyncScreenshotMaker()

    for scenario in SCENARIOS:
        print(f"Starting scenario: {scenario['name']}")
        await run_scenario(scenario, action_handler, image_provider)


asyncio.run(main())
