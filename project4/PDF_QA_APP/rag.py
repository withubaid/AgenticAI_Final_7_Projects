import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
load_dotenv()
def load_llm():

    llm = ChatGoogleGenerativeAI(
        model="gemini-2.5-flash",
        temperature=0
    )

    return llm
context = "\n\n".join(
    [doc.page_content for doc in results]
)
prompt = f"""
You are a helpful AI assistant.

Answer ONLY from the provided context.

If the answer is not available in the context, reply:

"I couldn't find the answer in the provided PDF."

Context:

{context}

Question:

{question}
"""
llm = load_llm()

response = llm.invoke(prompt)

print("\nAnswer:\n")

print(response.content)
docs = load_pdf("sample.pdf")

chunks = split_text(docs)

embeddings = create_embeddings()

vector_store = create_vector_store(chunks, embeddings)

retriever = get_retriever(vector_store)

question = input("Ask your question: ")

results = retriever.invoke(question)

context = "\n\n".join([doc.page_content for doc in results])

llm = load_llm()

prompt = f"""
Answer only from the given context.

Context:
{context}

Question:
{question}
"""

response = llm.invoke(prompt)

print("\nAnswer:\n")
print(response.content)
