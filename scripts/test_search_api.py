import requests

API_URL = "http://localhost:8000/vocaux/search"

test_cases = [
    {
        "question": "Mon enfant a été victime de moqueries en ligne, comment puis-je l'aider à gérer ses émotions ?",
        "audience": "adulte",
    },
    {
        "question": "Je ne comprends pas un message que j'ai reçu, que dois-je faire ?",
        "audience": "enfant",
    },
    {
        "question": "Comment poser un cadre sur le temps d'écran sans conflit avec mon ado ?",
        "audience": "adulte",
    },
    {
        "question": "J'ai vu une vidéo choquante sur les réseaux sociaux, comment réagir ?",
        "audience": "enfant",
    },
    {
        "question": "Que faire si je ressens beaucoup de colère après un message reçu ?",
        "audience": "enfant",
    },
    {
        "question": "Comment aider un jeune à formuler une réponse adaptée à un message difficile ?",
        "audience": "adulte",
    },
]

for i, case in enumerate(test_cases, 1):
    payload = {
        "question": case["question"],
        "audience": case["audience"],
        "max_distance": 0.3,
    }
    if case["audience"] == "enfant":
        payload["age_group"] = "11 à 15 ans"
    print(f"\nTest {i}: {payload['question']}")
    response = requests.post(API_URL, json=payload)
    print("Status:", response.status_code)
    try:
        print("Réponse:", response.json())
    except Exception as e:
        print("Erreur de parsing JSON:", e)
        print("Texte brut:", response.text)
