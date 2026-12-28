from itertools import combinations

from sentence_transformers import SentenceTransformer

SENTENCES = [
    "Backend engineer who builds APIs",
    "Python developer with FastAPI experience",
    "I have five years of Python experience",
    "I have no Python experience",
    "I love working in teams",
    "I hate working in teams",
    "Pastry chef in a busy hotel",
    "Accountant who prepares tax reports",
    "म पाइथन डेभलपर हुँ",  
    "It is raining in Kathmandu today",
]

# Turns each sentence into a list of 384 numbers.
model = SentenceTransformer("all-MiniLM-L6-v2")
embeddings = model.encode(SENTENCES)
print("Numbers per sentence:", embeddings.shape[1])

# Compares every sentence with every other one.
scores = model.similarity(embeddings, embeddings)
pairs = [
    (float(scores[i][j]), SENTENCES[i], SENTENCES[j])
    for i, j in combinations(range(len(SENTENCES)), 2)
]

for score, first, second in sorted(pairs, reverse=True):
    print(f"{score:.2f}  {first}  |  {second}")