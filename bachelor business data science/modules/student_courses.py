"""
Module Mes Cours pour les étudiants
Permet de consulter les cours et télécharger des exercices générés
"""

import streamlit as st
import random
from modules.database import get_courses, get_exercises, create_exercise
from modules.ai_generator import generate_exercises_with_ai, test_api_connection

st.title("📚 Mes Cours")
st.markdown("**Accédez aux cours de vos professeurs et téléchargez des exercices personnalisés**")

# Indicateur IA
if test_api_connection():
    st.success("✅ IA Gemini connectée - Génération d'exercices disponible")
else:
    st.warning("⚠️ IA non disponible - Exercices prédéfinis uniquement")

# Matières du B1 BDS UCO
MATIERES_B1 = [
    "Algorithmique et Programmation",
    "Compléments de Maths",
    "Exploitation des données",
    "Probabilités",
    "Statistique Descriptive",
    "Statistique Inférentielle",
    "Supports de cours Outils de pilotage 1"
]

tab1, tab2 = st.tabs(["📖 Cours Disponibles", "🎯 Mes Exercices Téléchargés"])

with tab1:
    st.header("📖 Cours Disponibles")
    
    # Filtres
    col1, col2, col3 = st.columns(3)
    
    with col1:
        matiere_filter = st.selectbox("Filtrer par matière", ["Toutes"] + MATIERES_B1)
    
    with col2:
        courses_list = get_courses()
        # Filtrer uniquement les cours visibles
        courses_list = [c for c in courses_list if c.get('visible', True)]
        prof_names = list(set([c['prof_name'] for c in courses_list]))
        prof_filter = st.selectbox("Filtrer par professeur", ["Tous"] + prof_names)
    
    with col3:
        niveau_filter = st.selectbox("Filtrer par niveau", ["Tous", "Débutant", "Intermédiaire", "Avancé"])
    
    # Appliquer les filtres
    filtered_courses = courses_list
    if matiere_filter != "Toutes":
        filtered_courses = [c for c in filtered_courses if c['matiere'] == matiere_filter]
    if prof_filter != "Tous":
        filtered_courses = [c for c in filtered_courses if c['prof_name'] == prof_filter]
    if niveau_filter != "Tous":
        filtered_courses = [c for c in filtered_courses if c['niveau'] == niveau_filter]
    
    st.markdown(f"**{len(filtered_courses)} cours trouvé(s)**")
    
    if not filtered_courses:
        st.info("Aucun cours disponible pour ces critères. Vos professeurs ajouteront bientôt du contenu !")
    
    for course in filtered_courses:
        with st.expander(f"📖 {course['chapitre']} - {course['matiere']} ({course['prof_name']})"):
            col1, col2 = st.columns([2, 1])
            
            with col1:
                st.markdown(f"**Professeur :** {course['prof_name']}")
                st.markdown(f"**Matière :** {course['matiere']}")
                st.markdown(f"**Niveau :** {course['niveau']}")
                date_str = course.get('date_upload', '')
                if date_str:
                    st.markdown(f"**Date d'ajout :** {date_str[:10]}")
            
            with col2:
                if course.get('keywords'):
                    st.markdown("**📌 Mots-clés :**")
                    for kw in course['keywords'][:5]:
                        st.markdown(f"- {kw}")
            
            st.markdown("---")
            st.markdown("**📄 Aperçu du contenu :**")
            content = course.get('content', '')
            st.markdown(content[:400] + "..." if len(content) > 400 else content)
            
            st.markdown("---")
            
            # Options de téléchargement
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.download_button(
                    label="📥 Télécharger le cours",
                    data=content,
                    file_name=f"{course['chapitre']}.txt",
                    mime="text/plain",
                    key=f"dl_cours_{course['id']}"
                )
            
            with col2:
                # Bouton pour générer des exercices
                if st.button(f"🎲 Générer Exercices", key=f"gen_ex_{course['id']}"):
                    st.session_state[f"generate_exercises_{course['id']}"] = True
            
            with col3:
                nb_ex_existants = course.get('nb_exercises_generated', 0)
                if nb_ex_existants > 0:
                    st.info(f"📝 {nb_ex_existants} exercices déjà générés")
            
            # Si demande de génération
            if st.session_state.get(f"generate_exercises_{course['id']}", False):
                st.markdown("---")
                st.markdown("### 🎯 Générer des Exercices Personnalisés")
                
                col1, col2 = st.columns(2)
                
                with col1:
                    nb_exercises = st.slider(
                        "Nombre d'exercices",
                        min_value=3,
                        max_value=15,
                        value=5,
                        key=f"slider_ex_{course['id']}"
                    )
                
                with col2:
                    include_corrige = st.checkbox("Inclure les corrections", value=True, key=f"corr_{course['id']}")
                
                if st.button("✨ Générer", type="primary", key=f"gen_btn_{course['id']}"):
                    with st.spinner("🤖 Génération en cours avec l'IA..."):
                        if test_api_connection():
                            # Générer avec IA
                            exercises = generate_exercises_with_ai(
                                course_content=content,
                                matiere=course['matiere'],
                                niveau=course['niveau'],
                                nb_exercises=nb_exercises
                            )
                            
                            if exercises:
                                # Préparer le fichier d'exercices
                                exercises_text = f"""
# EXERCICES - {course['chapitre']}
Matière : {course['matiere']}
Professeur : {course['prof_name']}
Niveau : {course['niveau']}
Généré le : {datetime.now().strftime('%d/%m/%Y à %H:%M')}

"""
                                
                                for i, ex in enumerate(exercises, 1):
                                    exercises_text += f"\n## Exercice {i} - {ex.get('type', 'Exercice')}\n\n"
                                    exercises_text += f"**Question :**\n{ex['question']}\n\n"
                                    
                                    if ex.get('type') == 'QCM' and ex.get('options'):
                                        exercises_text += "**Options :**\n"
                                        for j, opt in enumerate(ex['options'], 1):
                                            exercises_text += f"{j}. {opt}\n"
                                        exercises_text += "\n"
                                    
                                    if include_corrige:
                                        exercises_text += f"**Solution :**\n{ex.get('solution', 'N/A')}\n\n"
                                        if ex.get('explication'):
                                            exercises_text += f"**Explication :**\n{ex['explication']}\n\n"
                                    
                                    exercises_text += "---\n"
                                
                                st.success(f"✅ {len(exercises)} exercices générés avec succès !")
                                
                                # Bouton de téléchargement
                                st.download_button(
                                    label="📥 Télécharger les Exercices",
                                    data=exercises_text,
                                    file_name=f"Exercices_{course['chapitre']}.txt",
                                    mime="text/plain",
                                    key=f"dl_ex_gen_{course['id']}"
                                )
                                
                                # Sauvegarder dans l'historique de l'étudiant
                                if 'downloaded_exercises' not in st.session_state:
                                    st.session_state.downloaded_exercises = []
                                
                                st.session_state.downloaded_exercises.append({
                                    'course_id': course['id'],
                                    'course_name': course['chapitre'],
                                    'matiere': course['matiere'],
                                    'nb_exercises': len(exercises),
                                    'date': datetime.now().isoformat()
                                })
                                
                            else:
                                st.error("❌ Erreur lors de la génération des exercices")
                        else:
                            st.error("❌ IA non disponible. Impossible de générer des exercices pour le moment.")

with tab2:
    st.header("🎯 Mes Exercices Téléchargés")
    
    if 'downloaded_exercises' not in st.session_state or not st.session_state.downloaded_exercises:
        st.info("Vous n'avez pas encore téléchargé d'exercices. Allez dans l'onglet 'Cours Disponibles' pour commencer !")
    else:
        st.markdown(f"**{len(st.session_state.downloaded_exercises)} téléchargement(s)**")
        
        for i, download in enumerate(reversed(st.session_state.downloaded_exercises), 1):
            with st.expander(f"📝 {download['course_name']} - {download['matiere']}"):
                st.markdown(f"**Nombre d'exercices :** {download['nb_exercises']}")
                st.markdown(f"**Date de téléchargement :** {download['date'][:16]}")
                
                if st.button("🔄 Régénérer", key=f"regen_{i}"):
                    st.info("Retournez dans l'onglet 'Cours Disponibles' pour générer de nouveaux exercices")

# Importer datetime pour les timestamps
from datetime import datetime
