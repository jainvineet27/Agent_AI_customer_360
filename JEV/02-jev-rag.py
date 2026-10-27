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
    "wildlife": "animal zoology"
}

score_criteria = [
    "dissatisfied ",  "neutral", "satisfied", "happy", "amazing"
]

user_query_1 = "How many leave can be carry forward in a year"
user_query_2 = "what is apache spark"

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


# Build the state
states = []
for i, doc in enumerate(spark_sentences):
    states.append({"query": user_query_2,  "document":  {f"C{i+1}": doc}
                   })

    # "is_it_relevant": Noul(instructions="based on the user input, how relevant is the document to answer or support", criteria=NoulCriteria(true="if the user questions get relevant answer", false="if the user question does not get relevant answer")),
    # "which_category": Choice(instructions="based on the user question which category it fall ins", criteria=choice_criteria),
    # "rating": Score(instructions="based on user input determine the score based on following criteria", criteria=score_criteria)
questions = {
    f"C{i+1}": Noul(instructions=f"based on the user input, how relevant is the C{i+1} document to answer or support",
                    criteria=NoulCriteria(true="if the user questions get relevant answer", false="if the user question does not get relevant answer"))
    for i in range(len(spark_sentences))}


response = jev_client.system_one(state=states, questions=questions)
final_answer = []
for k, v in response.answers.items():
    print(k, ">>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>", v)
    if v.noul >= .7:
        final_answer.append(k)
print(final_answer)
