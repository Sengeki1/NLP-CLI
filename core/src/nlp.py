from settings import *

def train():
    with open("../utils/corpus.json", "+r") as file:
        corpus = json.load(file)["data"]

        intent_embeddings = []
        for i in range(len(corpus)):
            utterance_embeddings = model_embedding.encode(corpus[i]["utterances"])

            answers_embeddings = []
            for j in range(len(corpus[i]['answers'])):
                answers_embeddings.append(model_embedding.encode(corpus[i]['answers'][j]).tolist())

            intent_embeddings.append({
                "intent": corpus[i]["intent"],
                "utterances_embeddings": utterance_embeddings.tolist(),
                "answers_embeddings": answers_embeddings
            })
        file.close()

    with open("../utils/intent_corpus_embeddings.json", "w+") as file:
        file.write(json.dumps(intent_embeddings, indent=4))
        file.close()

def session(user_input: str):
    # pre-processing
    normalized_input = unicode_normalization("NFD", user_input.lower().strip())

    # embeddings
    user_embeddings = model_embedding.encode(normalized_input)

    with open("../utils/intent_corpus_embeddings.json", "+r") as file1, open('../utils/corpus.json') as file2:
        corpus_embeddings = json.load(file1)
        corpus = json.load(file2)["data"]

        index = 0
        similarity = 0
        for i in range(len(corpus_embeddings)):
            utterance_embeddings = corpus_embeddings[i]["utterances_embeddings"]
            intent_predition = cosine_similarity([user_embeddings], utterance_embeddings)[0][0]
            if (intent_predition > similarity): # similarity search 
                similarity = intent_predition
                index = i
        confidence = similarity

        answer = ""
        if (confidence < 0.65):  # confidence validation
            answer = random.choice(fallback_answers)
        else:
            similarity = 0
            for i in range(len(corpus[index]["answers"])):
                answer_embeddings = corpus_embeddings[index]["answers_embeddings"][i]
                answer_predition = cosine_similarity([user_embeddings], [answer_embeddings])[0][0]
                if (answer_predition > similarity):
                    similarity = answer_predition
                    answer = corpus[index]['answers'][i]

        # response
        return answer 


