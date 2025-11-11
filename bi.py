import os
import re
import csv
from langdetect import detect
from bs4 import BeautifulSoup
from datetime import datetime
from collections import Counter
import nltk

# Téléchargement des outils NLTK nécessaires
nltk.download('punkt', quiet=True)
nltk.download('averaged_perceptron_tagger', quiet=True)
nltk.download('maxent_ne_chunker', quiet=True)
nltk.download('words', quiet=True)

# === 1️⃣ Répertoire contenant les pages ===
DOSSIER_PAGES = "pages_telechargees"

# === 2️⃣ Fonction de nettoyage du texte ===
def nettoyer_texte(texte):
    texte = re.sub(r'\s+', ' ', texte)
    texte = texte.strip()
    return texte

# === 3️⃣ Fonction d’extraction d’informations ===
def extraire_infos(html_content, nom_fichier):
    soup = BeautifulSoup(html_content, 'html.parser')
    
    # ---- Titre ----
    titre = soup.title.string.strip() if soup.title else "Titre non trouvé"
    
    # ---- Contenu textuel ----
    texte = nettoyer_texte(soup.get_text())
    
    # ---- Langue ----
    try:
        langue = detect(texte)
    except:
        langue = "inconnue"
    
    # ---- Statistiques ----
    nb_caracteres = len(texte)
    nb_mots = len(texte.split())
    
    # ---- Date (jj-mm-aaaa) ----
    date_match = re.search(r'\b(\d{1,2})[/-](\d{1,2})[/-](\d{2,4})\b', texte)
    if date_match:
        jour, mois, annee = date_match.groups()
        if len(annee) == 2:
            annee = '20' + annee
        date_pub = f"{jour.zfill(2)}-{mois.zfill(2)}-{annee}"
    else:
        date_pub = "Non trouvée"
    
    # ---- Lieu concerné ----
    lieu_match = re.search(r'\b(?:à|au|en|dans|de)\s+([A-Z][a-zéèêàôûîç]+)', texte)
    lieu = lieu_match.group(1) if lieu_match else "Inconnu"
    
    # ---- Maladie concernée ----
    maladies = ['covid', 'choléra', 'dengue', 'grippe', 'paludisme', 'hépatite', 'rage', 'Ebola']
    maladie_trouvee = next((m for m in maladies if m.lower() in texte.lower()), "Inconnue")
    
    # ---- Source ----
    if 'facebook' in texte.lower() or 'twitter' in texte.lower():
        source = 'Réseaux sociaux'
    elif 'tv' in texte.lower() or 'radio' in texte.lower() or 'journal' in texte.lower():
        source = 'Média'
    elif 'ministère' in texte.lower() or 'oms' in texte.lower() or 'santé' in texte.lower():
        source = 'Site officiel'
    else:
        source = 'Autre'
    
    # ---- Résumés ----
    mots = texte.split()
    resume_50 = ' '.join(mots[:50])
    resume_100 = ' '.join(mots[:100])
    resume_150 = ' '.join(mots[:150])
    
    # ---- Entités nommées ----
    try:
        tokens = nltk.word_tokenize(texte)
        entities = nltk.ne_chunk(nltk.pos_tag(tokens))
        entites_nom = [chunk for chunk in entities if hasattr(chunk, 'label')]
        autres_entites = ', '.join(set([' '.join(c[0] for c in e.leaves()) for e in entites_nom]))
    except Exception:
        autres_entites = "Non détectées"
    
    # ---- Affichage terminal ----
    print(f"\n📄 Fichier : {nom_fichier}")
    print(f"📰 Titre : {titre}")
    print(f"🌍 Langue : {langue}")
    print(f"🔢 Caractères : {nb_caracteres} | Mots : {nb_mots}")
    print(f"📅 Date : {date_pub}")
    print(f"📍 Lieu : {lieu}")
    print(f"🦠 Maladie : {maladie_trouvee}")
    print(f"🗞️ Source : {source}")
    print(f"📝 Résumé (50 mots) : {resume_50}...")
    print(f"📝 Résumé (100 mots) : {resume_100}...")
    print(f"📝 Résumé (150 mots) : {resume_150}...")
    print(f"🏛️ Autres entités : {autres_entites}")
    
    return {
        "fichier": nom_fichier,
        "titre": titre,
        "langue": langue,
        "nb_caracteres": nb_caracteres,
        "nb_mots": nb_mots,
        "date_publication": date_pub,
        "lieu": lieu,
        "maladie": maladie_trouvee,
        "source": source,
        "resume_50": resume_50,
        "resume_100": resume_100,
        "resume_150": resume_150,
        "autres_entites": autres_entites
    }

# === 4️⃣ Traitement principal ===
def main():
    donnees = []
    for fichier in os.listdir(DOSSIER_PAGES):
        if fichier.endswith(".html") or fichier.endswith(".txt"):
            chemin = os.path.join(DOSSIER_PAGES, fichier)
            with open(chemin, 'r', encoding='utf-8', errors='ignore') as f:
                contenu = f.read()
                infos = extraire_infos(contenu, fichier)
                donnees.append(infos)
    
    # Sauvegarde CSV
    with open('dataset_news.csv', 'w', newline='', encoding='utf-8') as csvfile:
        champs = list(donnees[0].keys())
        writer = csv.DictWriter(csvfile, fieldnames=champs)
        writer.writeheader()
        writer.writerows(donnees)
    
    print("\n🎯 Dataset complet enregistré dans : dataset_news.csv ✅")

if __name__ == "__main__":
    main()
