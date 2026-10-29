from openai import OpenAI
from dotenv import load_dotenv, find_dotenv

from agents import Agent
from agents import tool, function_tool

from agents import Runner

load_dotenv()

print("Helo")

agent = Agent(name="helpful agent",
              instructions="you are helpful assintant, please answer user question",  model="gpt-5.6-luna")
output = Runner.run_sync(
    starting_agent=agent, input="Explain about apache spark in 10 words",
)

print(output.final_output)
