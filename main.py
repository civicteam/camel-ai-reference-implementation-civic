import os
import asyncio
from dotenv import load_dotenv
from camel.toolkits.mcp_toolkit import MCPToolkit
from camel.utils.mcp_client import MCPClient, ServerConfig
from camel.agents import ChatAgent
from camel.models import ModelFactory
from camel.types import ModelPlatformType

load_dotenv()

async def main():
    client = MCPClient(config=ServerConfig(
        url=os.environ.get("CIVIC_URL", "https://nexus.civic.com/hub/mcp"),
        headers={"Authorization": f"Bearer {os.environ['CIVIC_TOKEN']}"},
    ))
    toolkit = MCPToolkit(clients=[client])

    await toolkit.connect()
    try:
        tools = toolkit.get_tools()
        print(f"Loaded {len(tools)} tools from Civic")

        model = ModelFactory.create(
            model_platform=ModelPlatformType.ANTHROPIC,
            model_type="claude-sonnet-4-6",
        )
        agent = ChatAgent(
            system_message="You are a helpful assistant with access to external tools through Civic.",
            model=model,
            tools=tools,
        )
        response = agent.step("What tool categories do you have? Be brief.")
        print(response.msgs[0].content)
    finally:
        await toolkit.disconnect()

if __name__ == "__main__":
    asyncio.run(main())
