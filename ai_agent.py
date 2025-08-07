from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from langchain_mcp_adapters.tools import load_mcp_tools
from langgraph.prebuilt import create_react_agent
from langchain_openai import ChatOpenAI
from dotenv import load_dotenv
import asyncio
import os

load_dotenv()

model = ChatOpenAI(
    model="z-ai/glm-4.5",
    temperature = 0,
    openai_api_key = os.getenv("OPENAI_API_KEY")

)

server_params = StdioServerParameters(
    command = "nxp",
    env = {
        "FIRECRAWL_API_KEY": os.getenv("FIRECRAWL_API_KEY"),
    },
    args = ["firecrawl-mcp"]
)

async def main():
    async with stdio_client(server_params) as (read,write):
        async with ClientSession(read,write) as session:
            await session.intialize()
            tools = await load_mcp_tools(session)
            agent = creat_react_agent(model,tools)

            message = [{
                "role":"system",
                "content":"You are a helpfull ai assistant that can scrape websites, crwal pages,and extract datausing firecrawl tools.think step by step and use the appropriate tools to help the user."
            }]

            while True:
                user_input = input("\n You:")
                if user_input == "quit":
                    print("good bye boss")
                    break


                message.append({"role":"user","content":user_input[:175000]})

                try:
                    agent_response = await agent.ainvoke({"message":message})
                    ai_message = agent_response["message"][-1].content
                    print("\n agent:", ai_message)
                except Exception as e:
                    print("\n Error:",e)



if __name__ == "__main__":
    asyncio.run(main())