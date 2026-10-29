from dotenv import load_dotenv, find_dotenv
from agents import Runner, Agent, function_tool, tool
import asyncio
from agents.extensions.memory import AdvancedSQLiteSession
import random

load_dotenv(find_dotenv())


my_session = AdvancedSQLiteSession(
    create_tables=True, db_path="conversation.db", session_id='session_'+str(random.randint(1, 10)))
agent = Agent(model="gpt-5.6-luna",
              instructions="You are a helpful assistant", name="SQL Agent")


async def main():
    while True:
        user_input = input("Ask questions: ")
        if user_input in ('', 'exit'):
            break

        result = await Runner.run(starting_agent=agent, input=user_input, session=my_session)

        print(result.final_output)

asyncio.run(main())
