from openai import OpenAI
import numpy as np
from dotenv import load_dotenv

load_dotenv()
# so this loads the environmental variables not the dependencies

# this looks for .env file
# reads each line
# puts the key value pairs into os.environ (python built in library of environmental variables)


# os --> this is pythons built in module
# u use it to talk to operating systems
# inside here lives os.environ , a directory of all environmental variables that currently exist in your python running process


client = OpenAI()

texts = [
    "A margarita costs 1200 yen at BarTicket.",
    "Highballs are 800 yen during happy hour.",
    "Kubernetes orchestrates containers.",
]

resp = client.embeddings.create(model="text-embedding-3-small", input=texts)
vectors = np.array([d.embedding for d in resp.data])


def cos(a, b):
    return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))


# here u are comparing the query to the embed where it relates too
# float is a number with a decimal point

query_text = "how much is a highball?"
query_vec = (
    client.embeddings.create(model="text-embedding-3-small", input=[query_text])
    .data[0]
    .embedding
)

print(f"Query: {query_text}\n")
for text, v in zip(texts, vectors):
    print(f"{cos(query_vec, v):.3f}  {text}")
# query_vec and v are a, b for cos , in corrlattion to calliung the cos function
# what is .3f , format specifier , 3 digits after the decimal
# embeddings are floats not numbers
# for example what embedding looks like
# [0.0132, -0.0481, 0.2214, -0.0053, 0.1176, ..., -0.0098]
