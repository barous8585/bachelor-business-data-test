# 🎓 COMPTES DÉMO - GUIDE D'UTILISATION

## 🔐 Comptes de Test Disponibles

### 👨‍🏫 Professeurs

#### 1. Professeur Démo (compte basique)
- **Username** : `prof_demo`
- **Password** : `prof123`
- **Email** : prof@demo.fr
- **Nom complet** : Professeur Démo

#### 2. Dr. Martin (compte réaliste)
- **Username** : `martin`
- **Password** : `martin123`
- **Email** : martin@uco.fr
- **Nom complet** : Dr. Martin

---

### 🎓 Étudiants

#### 1. Étudiant Démo (compte basique)
- **Username** : `etudiant_demo`
- **Password** : `etudiant123`
- **Email** : etudiant@demo.fr
- **Nom complet** : Étudiant Démo

#### 2. Sophie Durand (compte réaliste)
- **Username** : `sophie`
- **Password** : `sophie123`
- **Email** : sophie@uco.fr
- **Nom complet** : Sophie Durand
- **Promotion** : B1 2025-2026

---

## 🚀 Comment Tester l'Application

### 1. Lancer l'application
```bash
cd "/Users/thiernoousmanebarry/Desktop/bachelor business data science"
streamlit run app.py --server.port 8521
```

### 2. Tester l'Espace Professeur

**Connexion :**
1. Ouvrir http://localhost:8521
2. Onglet "🔐 Connexion"
3. Username : `martin`
4. Password : `martin123`
5. Cliquer "Se connecter"

**Fonctionnalités à tester :**
- ✅ Tableau de bord professeur
- ✅ 📤 Gérer Mes Cours → Uploader un cours (TXT/Markdown)
- ✅ Voir les statistiques (nombre de cours uploadés)
- ✅ Vérifier que les exercices sont générés automatiquement

### 3. Tester l'Espace Étudiant

**Connexion :**
1. Se déconnecter du compte professeur
2. Username : `sophie`
3. Password : `sophie123`
4. Cliquer "Se connecter"

**Fonctionnalités à tester :**
- ✅ Navigation étudiante (12 outils disponibles)
- ✅ **📚 Mes Cours** :
  - Voir les cours uploadés par les profs
  - Télécharger le contenu d'un cours
  - **🎲 Générer Exercices** :
    - Choisir le nombre (3-15)
    - Avec/sans corrections
    - Télécharger le fichier TXT
- ✅ **🎯 Mes Exercices** :
  - Mode Liste : voir tous les exercices
  - Mode Quiz : quiz aléatoire avec scoring
  - Statistiques de progression

---

## 🧪 Scénario de Test Complet

### Étape 1 : En tant que Professeur (martin)
1. Se connecter
2. Aller dans "📤 Gérer Mes Cours"
3. Uploader un cours :
   - Matière : Probabilités
   - Niveau : Intermédiaire
   - Fichier : cours_proba.txt (contenu au choix)
4. Vérifier que le cours apparaît dans la liste
5. Se déconnecter

### Étape 2 : En tant qu'Étudiant (sophie)
1. Se connecter
2. Aller dans "📚 Mes Cours"
3. Voir le cours de Probabilités uploadé par Dr. Martin
4. Cliquer "📥 Télécharger le Cours"
5. Cliquer "🎲 Générer Exercices" :
   - Choisir 10 exercices
   - Avec corrections
   - Télécharger le fichier
6. Aller dans "🎯 Mes Exercices"
7. Essayer le Mode Quiz :
   - 5 questions aléatoires
   - Répondre aux QCM
   - Voir le score final

---

## 🔧 Résolution de Problèmes

### Le compte ne se connecte pas
- Vérifier que vous avez bien lancé `python3 create_demo_accounts.py`
- Les mots de passe sont sensibles à la casse (minuscules uniquement)

### Les comptes existent déjà
- C'est normal ! Le script ne les crée que s'ils n'existent pas
- Vous pouvez utiliser directement les identifiants ci-dessus

### Créer de nouveaux comptes démo
```bash
python3 create_demo_accounts.py
```

---

## 📊 Base de Données

**Fichier** : `bachelor_app.db`

**Tables utilisées** :
- `users` : comptes utilisateurs
- `courses` : cours uploadés par les professeurs
- `exercises` : exercices générés
- `exercise_attempts` : historique des tentatives

---

## 🎯 Prochaines Étapes

Une fois les tests validés :
1. ✅ Corriger les bugs éventuels
2. ✅ Pusher sur GitHub
3. ✅ Déployer sur Streamlit Cloud
4. ✅ Configurer les secrets (GEMINI_API_KEY)

---

*Document créé le 6 février 2026*
