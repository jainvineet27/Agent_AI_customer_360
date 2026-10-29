from agents import Agent
from agents import Runner
from agents import function_tool
from dotenv import load_dotenv, find_dotenv
from functools import *

load_dotenv(find_dotenv())
print("Hello to aplpication 2")


@function_tool
def add(a: int, b: int):
    '''add two numbers'''
    return a+b


@function_tool
def subtract(a: int, b: int):
    "substract two numbers"
    return abs(a-b)


agent = Agent(instructions="you are a helpful assistanct, use tool where required",
              model="gpt-5.6-luna",
              name="simple2",
              tools=[add, subtract])

result = Runner.run_sync(
    starting_agent=agent, input="please give em first sum then substraction of 10 and 5 ")


print(result.final_output)
