import torch
import os
import numpy as np
from sentence_transformers import SentenceTransformer, util
import re
import time
# ----------------------------------
# 1. Load model on GPU
# ----------------------------------
device = "cuda" if torch.cuda.is_available() else "cpu"
print("Using device:", device)

model = SentenceTransformer("all-mpnet-base-v2", device=device)

num_threads = os.cpu_count()
torch.set_num_threads(num_threads-6)
torch.set_num_interop_threads(num_threads-6)

# ----------------------------------
# 2. Sentence splitter
# ----------------------------------
def split_into_sentences(text):
    sentences = re.split(r'(?<=[.!?])\s+', text.strip())
    return [s for s in sentences if len(s.split()) > 3]


# ----------------------------------
# 3. MMR for one document
# ----------------------------------
def mmr_select(sentences, sentence_embeddings, top_k=3, lambda_param=0.7):

    if len(sentences) <= top_k:
        return sentences

    doc_embedding = torch.mean(sentence_embeddings, dim=0, keepdim=True)
    sim_to_doc = util.cos_sim(sentence_embeddings, doc_embedding)

    selected_indices = []

    for _ in range(top_k):

        if len(selected_indices) == 0:
            idx = torch.argmax(sim_to_doc).item()
            selected_indices.append(idx)
            continue

        remaining = list(set(range(len(sentences))) - set(selected_indices))
        mmr_scores = []

        selected_tensor = sentence_embeddings[selected_indices]

        for idx in remaining:
            relevance = sim_to_doc[idx]

            diversity = torch.max(
                util.cos_sim(
                    sentence_embeddings[idx].unsqueeze(0),
                    selected_tensor
                )
            )

            mmr_score = lambda_param * relevance - (1 - lambda_param) * diversity
            mmr_scores.append(mmr_score.item())

        best_idx = remaining[np.argmax(mmr_scores)]
        selected_indices.append(best_idx)

    selected_indices.sort()
    return [sentences[i] for i in selected_indices]


# ----------------------------------
# 4. TRUE Batch summarization (50 docs)
# ----------------------------------
def batch_summarize(documents, top_k=3,batch_size=64):

    # Step 1: Split all documents into sentences
    all_sentences = []
    doc_sentence_counts = []

    for doc in documents:
        sentences = split_into_sentences(doc)
        doc_sentence_counts.append(len(sentences))
        all_sentences.extend(sentences)

    # Step 2: Encode ALL sentences in one GPU batch
    all_embeddings = model.encode(
        all_sentences,
        batch_size=batch_size,          # safe for most GPUs
        convert_to_tensor=True,
        show_progress_bar=True
    )

    # Step 3: Reconstruct per document
    summaries = []
    index = 0

    for count in doc_sentence_counts:
        sentences = all_sentences[index:index+count]
        sentence_embeddings = all_embeddings[index:index+count]

        summary = mmr_select(
            sentences,
            sentence_embeddings,
            top_k=top_k
        )

        summaries.append(" ".join(summary))
        index += count

    return summaries


# ----------------------------------
# 5. Example with 50 documents
# ----------------------------------
# if __name__ == "__main__":

    # Example: simulate 50 documents

    # documents = [
    #     """Artificial intelligence is transforming industries worldwide.
    #     Companies are adopting AI to improve efficiency and reduce costs.
    #     Machine learning models are being deployed in healthcare and finance.
    #     However, ethical concerns remain about bias and transparency.
    #     Governments are introducing regulations to address these issues.
    #     AI research continues to accelerate globally."""
    # ] * 50 # simulate batch of 50 docs

    # start_time=time.time()
    # summaries = batch_summarize(documents, top_k=3,batch_size=32)
    # end_time=time.time()

