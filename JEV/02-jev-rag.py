from dotenv import load_dotenv
from openai import OpenAI
from typesafe_sdk import TypeSafeClient
from typesafe_sdk import Noul, NoulCriteria, Choice, Score
import os
import json
import requests
import pandas as pd
import numpy as np


load_dotenv()

jev_client = TypeSafeClient()
client = OpenAI()

choice_criteria = {
    "technology": "python , spark , cloud , infrastructure, sql , java",
    "nature": "flowers trees root , rainbow sushine",
    "robotics": "computer robotics , machinery ",
    "art": "pcitures , canvas paintings",
    "abstract": "some random  arts or pciture or gallery metro  or subways ",
    "wildlife": "animal zoology",
    "hr": "employee leave policy , salary , benefits , holidays"
}

score_criteria = [
    "sev 1 : dissatsifed ",  "sev 2  : neutral", " sev 3 : satisfied happy and content"
]

user_queries = [ "How many leave can be carry forward in a year",  "why spark is lazy ,how lazy loading and cache and persist works"]

spark_sentences = [
    "Apache Spark is an open-source, distributed computing system designed for fast processing of large-scale datasets.",
    "It was originally developed at UC Berkeley's AMPLab in 2009 and later donated to the Apache Software Foundation.",
    "Unlike Apache Hadoop MapReduce, Spark processes data primarily in-memory (RAM), making it up to 100 times faster for certain workloads.",
    "The core building block of Spark is the Resilient Distributed Dataset (RDD), a fault-tolerant collection of data partitioned across cluster nodes.",
    "Spark provides high-level APIs in multiple programming languages, including Python (PySpark), Scala, Java, and R.",
    "Spark SQL allows developers to query structured data using standard SQL syntax alongside DataFrames and Datasets.",
    "For real-time applications, Spark Streaming and Structured Streaming process continuous streams of incoming data with low latency.",
    "MLlib is Spark's built-in machine learning library, offering scalable algorithms for classification, regression, clustering, and collaborative filtering.",
    "Spark includes GraphX, an API optimized for graph computation and graph-parallel analysis.",
    "It can run as an independent standalone cluster or integrate with resource managers like Kubernetes, Apache Mesos, and Hadoop YARN.",
]


questions = {
    "is_it_urgent": Noul(instructions="based on the `user_query` can you please whether this is urgent"),
    "which_category": Choice(instructions="based on the `user_query` which category it fall ins", criteria=choice_criteria),
    "rating": Score(instructions="based on the `user_query` determine the score based on following criteria", criteria=score_criteria),
    "is_answerable_from_context": Noul(instructions="can the `user_query` be answered using only the context chunks C1 to C10")
}

# One call per query so each question gets its own answers
for user_query in user_queries:
    state = {"user_query": user_query}
    for i, doc in enumerate(spark_sentences):
        state[f"C{i+1}"] = doc
    
    response = jev_client.system_one(state=state, questions=questions)

    print(f"\n===== QUERY: {user_query} =====")
    for k, v in response.answers.items():
        print(k, ">>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>", v)

