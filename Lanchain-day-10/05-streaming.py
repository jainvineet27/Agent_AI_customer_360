from langchain_core.prompts import PromptTemplate
from langchain_openai import ChatOpenAI
from dotenv import load_dotenv

load_dotenv()


# 1. PromptTemplate banana
# Yahan {topic} ek variable hai jismein hum runtime par value pass karenge.
prompt = PromptTemplate.from_template(template= "Tell me a short and funny joke about {topic}.")

# 2. LLM Model initialize karna
model = ChatOpenAI(model="gpt-5.6-luna")

# 3. Chain banana (Prompt ko model ke sath connect karna)
chain = prompt | model

# --- 1. INVOKE METHOD (Single Output ke liye) ---
# Invoke ek baar mein poora response generate karke deta hai.
print("--- INVOKE OUTPUT ---")
response = chain.invoke({"topic": "programming"})
print(response.content)

print("\n" + "="*40 + "\n")

# --- 2. STREAM METHOD (Real-time chunk-by-chunk output ke liye) ---
# Stream method response ko tukdo (chunks) mein real-time print karta hai.
print("--- STREAM OUTPUT ---")
for chunk in chain.stream({"topic": "artificial intelligence"}):
    print(chunk.content, end="", flush=True)
print()