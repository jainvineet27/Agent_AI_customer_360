import asyncio
from agents import function_tool, Agent
from agents import Runner
from dotenv import load_dotenv, find_dotenv

load_dotenv(find_dotenv())

agent = Agent(model="gpt-5.6-luna",
              instructions="you are a helpful assistanct which asnwer user question and leverage tool where required", name="simple2")


async def main(query: str):
    result = await Runner.run(starting_agent=agent, input=query)
    print(result.final_output)

query = "Explain me apache spark latest vesrsion in 50 words or less"
asyncio.run(main(query))
