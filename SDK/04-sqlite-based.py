from dotenv import load_dotenv, find_dotenv

from agents import Agent, Runner, SQLiteSession
import asyncio

load_dotenv(find_dotenv())

my_session = SQLiteSession("herewestore")
agent = Agent(instructions="you are helpful assistant answer user question in less than 50 words",
              model="gpt-5.6-luna",
              name='simple',
              tools=[])


async def main():
    while True:
        user_input = input("Ask questions: ")
        if user_input in ('', 'exit'):
            print("\n\n ================= See you soon  ============\sn\n ")
            break
        else:
            result = await Runner.run(starting_agent=agent,
                                      input=user_input, session=my_session)
            print(result.final_output)


asyncio.run(main())
