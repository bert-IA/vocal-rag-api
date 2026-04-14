import requests
import json

API_URL = "http://localhost:8000/vocaux/search"

# --- Cas normaux : on s'attend à des résultats ---
cas_normaux = [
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
        "max_distance": 0.35,  # seuil élargi : question légitime mais formulation éloignée des transcriptions
    },
    {
        "question": "Comment aider un jeune à formuler une réponse adaptée à un message difficile ?",
        "audience": "adulte",
    },
]

# --- Cas sans résultat : max_distance très faible pour forcer le déclenchement de la section 2.3 ---
cas_sans_resultat = [
    {
        "question": "Comment accompagner un enfant qui s'est fait usurper son identité sur un jeu en ligne ?",
        "audience": "adulte",
    },
    {
        "question": "Mon fils a reçu des photos inappropriées envoyées par un inconnu, que faire ?",
        "audience": "adulte",
    },
    {
        "question": "Comment expliquer le droit à l'image à un enfant de 8 ans ?",
        "audience": "enfant",
        "age_group": "moins de 11 ans",
    },
]


def afficher_resultat(
    i: int, question: str, response: requests.Response, max_distance: float
) -> None:
    print(f"\n{'=' * 60}")
    print(f"Test {i}: {question}")
    print(f"HTTP: {response.status_code} | max_distance: {max_distance}")
    try:
        data = response.json()
        status = data.get("status")
        message = data.get("message")
        results = data.get("results", [])
        missing = data.get("missing_request")

        if status == "demand_sent":
            print(">>> AUCUN RÉSULTAT — demande transmise à l'admin <<<")
            print(f"Message : {message}")
            print("Détail de la demande structurée :")
            print(json.dumps(missing, indent=2, ensure_ascii=False))
        else:
            print(f"Résultats trouvés : {len(results)}")
            for r in results:
                print(f"  - {r.get('file_path')} (distance: {r.get('distance'):.3f})")
                print(f"    Thème : {r.get('main_theme')}")
            print(f"\n  Réponse LLM :\n  {message}")
    except Exception as e:
        print(f"Erreur de parsing JSON: {e}")
        print(f"Texte brut: {response.text}")


print("\n" + "=" * 60)
print("TESTS CAS NORMAUX (résultats attendus)")
print("=" * 60)

for i, case in enumerate(cas_normaux, 1):
    max_distance = case.get("max_distance", 0.25)
    payload = {
        "question": case["question"],
        "audience": case["audience"],
        "max_distance": max_distance,
    }
    if "age_group" in case:
        payload["age_group"] = case["age_group"]
    elif case["audience"] == "enfant":
        payload["age_group"] = "11 à 15 ans"
    response = requests.post(API_URL, json=payload)
    afficher_resultat(i, case["question"], response, max_distance)

print("\n\n" + "=" * 60)
print("TESTS CAS SANS RÉSULTAT (déclenchement section 2.3)")
print("=" * 60)

for i, case in enumerate(cas_sans_resultat, 1):
    max_distance = 0.05  # seuil très bas pour forcer l'absence de résultats
    payload = {
        "question": case["question"],
        "audience": case["audience"],
        "max_distance": max_distance,
    }
    if "age_group" in case:
        payload["age_group"] = case["age_group"]
    response = requests.post(API_URL, json=payload)
    afficher_resultat(i, case["question"], response, max_distance)
