import requests

# Exemple de test pour l'API de recherche vocale
API_URL = "http://localhost:8000/vocaux/search"

payload = {
    "question": "Comment aider mon enfant face à un contenu dérangeant sur les réseaux sociaux ?",
    "audience": "adulte",
    # "age_group":
    "max_distance": 0.2,
}

response = requests.post(API_URL, json=payload)

print("Status:", response.status_code)
print("Réponse:", response.json())
