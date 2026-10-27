from dotenv import load_dotenv
from openai import OpenAI
from langchain_openai import OpenAIEmbeddings, OpenAI
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser, json
from pydantic import BaseModel, Field
from chromadb import Client
from pypdf import PdfReader
from typesafe_sdk import NoulCriteria, Noul, Choice, Score
from typesafe_sdk import TypeSafeClient
