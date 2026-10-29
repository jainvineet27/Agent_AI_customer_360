from dotenv import load_dotenv, find_dotenv
from agents import Runner, Agent
import asyncio
from my_tools import list_tables, get_schema, execute_query
from agents.extensions.memory import AdvancedSQLiteSession
import random
from working_rag import similarity_search_for_agents
load_dotenv(find_dotenv())

my_session = AdvancedSQLiteSession(
    create_tables=True, db_path="conversation.db", session_id='session_'+str(random.randint(1, 10)))


sql_agent = Agent(model="gpt-5.6-luna",
                  name="SQL Agent",
                  instructions="You are helpful SQL assistant, you make a call to the tool whenever required",
                  tools=[list_tables, get_schema, execute_query, similarity_search_for_agents])

hr_agent = Agent(model="gpt-5.6-luna",
                 name="HR Agent",
                 instructions="You are helpful HR Agent ,you would be reading doucmentation whenever required to answer user questions",
                 tools=[list_tables, get_schema, execute_query, similarity_search_for_agents])

orchestrator_agent = Agent(name="Orchestrator",
                           model="gpt-5.6-luna",
                           instructions="You are a coordinating agent which is goingto be starting point for our application , You would be identifiying based on the context of user question which tool or agent to call",
                           tools=[sql_agent.as_tool(tool_name="SQL_Agent", tool_description="you would be querying postgres database in order to run sql based queries"),
                                  hr_agent.as_tool(tool_name="HR_Agent", tool_description="You are going to answer user question whenver policy  related questions would be asked")])


async def main():
    while True:
        user_input = input("Ask questions:")
        if user_input in ('', 'exit'):
            break
        else:
            result = await Runner.run(starting_agent=orchestrator_agent,
                                      input=user_input, session=my_session)
            print(result.final_output)


asyncio.run(main())
