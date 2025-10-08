from sentence_transformers import SentenceTransformer

model = SentenceTransformer('all-MiniLM-L6-v2')

def get_embeddings(text_list: list):
    return model.encode(" ".join(text_list)).tolist()
