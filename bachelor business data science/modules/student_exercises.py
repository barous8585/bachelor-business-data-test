"""
Module Mes Exercices pour les étudiants
Permet de pratiquer les exercices générés par les professeurs
"""

import streamlit as st
import random
from modules.database import get_exercises

st.title("🎯 Mes Exercices")
st.markdown("**Pratiquez avec les exercices générés par vos professeurs**")

# Récupérer tous les exercices
all_exercises = get_exercises()

if not all_exercises:
    st.info("🎓 Aucun exercice disponible pour le moment. Vos professeurs ajouteront bientôt du contenu !")
    st.markdown("En attendant, vous pouvez :")
    st.markdown("- Consulter les cours dans **📚 Mes Cours**")
    st.markdown("- Générer vos propres exercices depuis les cours")
    st.markdown("- Explorer les **📈 Cas Business** pour vous entraîner")
    st.stop()

# Filtres
col1, col2, col3 = st.columns(3)

with col1:
    matieres = list(set([ex['matiere'] for ex in all_exercises]))
    matiere_filter = st.selectbox("Filtrer par matière", ["Toutes"] + sorted(matieres))

with col2:
    types = list(set([ex.get('type', 'Exercice') for ex in all_exercises]))
    type_filter = st.selectbox("Filtrer par type", ["Tous"] + sorted(types))

with col3:
    niveaux = list(set([ex.get('niveau', 'Intermédiaire') for ex in all_exercises]))
    niveau_filter = st.selectbox("Filtrer par niveau", ["Tous"] + sorted(niveaux))

# Appliquer les filtres
filtered_exercises = all_exercises

if matiere_filter != "Toutes":
    filtered_exercises = [ex for ex in filtered_exercises if ex['matiere'] == matiere_filter]

if type_filter != "Tous":
    filtered_exercises = [ex for ex in filtered_exercises if ex.get('type', 'Exercice') == type_filter]

if niveau_filter != "Tous":
    filtered_exercises = [ex for ex in filtered_exercises if ex.get('niveau', 'Intermédiaire') == niveau_filter]

st.markdown(f"**{len(filtered_exercises)} exercice(s) trouvé(s)**")

# Bouton d'export PDF
if filtered_exercises:
    col_export1, col_export2 = st.columns([3, 1])
    with col_export2:
        if st.button("📥 Exporter en PDF", key="export_pdf_btn"):
            from modules.pdf_exporter import create_exercises_pdf_download
            
            # Préparer les infos de cours
            course_info = {
                'title': f"Exercices - {matiere_filter if matiere_filter != 'Toutes' else 'Toutes matières'}",
                'subject': matiere_filter if matiere_filter != "Toutes" else "Mixte",
                'level': niveau_filter if niveau_filter != "Tous" else "Mixte",
                'prof_name': 'UCO Data Science Hub'
            }
            
            # Convertir les exercices au bon format
            exercises_for_pdf = []
            for ex in filtered_exercises:
                exercises_for_pdf.append({
                    'title': f"{ex.get('type', 'Exercice')} - {ex['matiere']}",
                    'exercise_type': ex.get('type', 'Exercice'),
                    'difficulty': ex.get('niveau', 'Intermédiaire'),
                    'question': ex.get('question', ''),
                    'options': '\n'.join(ex.get('options', [])) if isinstance(ex.get('options'), list) else ex.get('options', ''),
                    'solution': ex.get('solution', ''),
                    'explanation': ex.get('explication', '')
                })
            
            pdf_buffer, filename = create_exercises_pdf_download(exercises_for_pdf, course_info)
            
            st.download_button(
                label="💾 Télécharger le PDF",
                data=pdf_buffer,
                file_name=filename,
                mime="application/pdf",
                key="download_pdf_exercises"
            )

st.markdown("---")

# Modes d'affichage
tab1, tab2, tab3 = st.tabs(["📋 Liste", "🎲 Mode Aléatoire", "📊 Mes Statistiques"])

with tab1:
    st.markdown("### 📋 Tous les Exercices")
    
    if not filtered_exercises:
        st.info("Aucun exercice ne correspond à ces critères")
    
    for i, ex in enumerate(filtered_exercises, 1):
        with st.expander(f"{i}. {ex.get('type', 'Exercice')} - {ex['matiere']} (Niveau {ex.get('niveau', 'Intermédiaire')})"):
            st.markdown(f"**📝 Question :**")
            st.markdown(ex['question'])
            
            if ex.get('type') == 'QCM' and ex.get('options'):
                st.markdown("**Options :**")
                for j, opt in enumerate(ex['options'], 1):
                    st.markdown(f"{j}. {opt}")
            
            # Solution cachée par défaut
            with st.expander("💡 Voir la solution"):
                if ex.get('solution'):
                    st.success(f"**Solution :** {ex['solution']}")
                
                if ex.get('explication'):
                    st.info(f"**Explication :** {ex['explication']}")
                
                if ex.get('concepts'):
                    st.markdown(f"**Concepts clés :** {', '.join(ex['concepts'])}")
            
            # Boutons d'interaction
            col1, col2, col3 = st.columns(3)
            
            with col1:
                if st.button("✅ Compris", key=f"ok_{ex['id']}"):
                    if 'completed_exercises' not in st.session_state:
                        st.session_state.completed_exercises = set()
                    st.session_state.completed_exercises.add(ex['id'])
                    st.success("Exercice marqué comme compris !")
            
            with col2:
                if st.button("❓ Besoin d'aide", key=f"help_{ex['id']}"):
                    st.info("💬 Posez votre question dans le **🤝 Forum d'Entraide** !")
            
            with col3:
                if ex['id'] in st.session_state.get('completed_exercises', set()):
                    st.success("✅")

with tab2:
    st.markdown("### 🎲 Mode Quiz Aléatoire")
    
    if not filtered_exercises:
        st.info("Aucun exercice disponible pour ce mode")
    else:
        st.markdown("**Testez vos connaissances avec des exercices aléatoires !**")
        
        col1, col2 = st.columns(2)
        
        with col1:
            nb_questions = st.slider("Nombre d'exercices", min_value=3, max_value=min(20, len(filtered_exercises)), value=5)
        
        with col2:
            if st.button("🎲 Lancer le Quiz", type="primary"):
                st.session_state.quiz_exercises = random.sample(filtered_exercises, nb_questions)
                st.session_state.quiz_active = True
                st.session_state.quiz_index = 0
                st.session_state.quiz_score = 0
                st.rerun()
        
        # Quiz actif
        if st.session_state.get('quiz_active', False):
            quiz_ex = st.session_state.quiz_exercises
            idx = st.session_state.quiz_index
            
            if idx < len(quiz_ex):
                current_ex = quiz_ex[idx]
                
                st.progress((idx + 1) / len(quiz_ex))
                st.markdown(f"### Question {idx + 1} / {len(quiz_ex)}")
                
                st.markdown(f"**Matière :** {current_ex['matiere']} | **Type :** {current_ex.get('type', 'Exercice')}")
                st.markdown("---")
                st.markdown(current_ex['question'])
                
                if current_ex.get('type') == 'QCM' and current_ex.get('options'):
                    st.markdown("**Choisissez la bonne réponse :**")
                    
                    answer = st.radio(
                        "Options",
                        current_ex['options'],
                        key=f"quiz_q_{idx}",
                        label_visibility="collapsed"
                    )
                    
                    if st.button("✅ Valider ma réponse", key=f"validate_{idx}"):
                        correct_idx = current_ex.get('correct_index', 0)
                        if current_ex['options'].index(answer) == correct_idx:
                            st.success("✅ Bonne réponse !")
                            st.session_state.quiz_score += 1
                        else:
                            st.error(f"❌ Mauvaise réponse. La bonne réponse était : {current_ex['options'][correct_idx]}")
                        
                        if current_ex.get('explication'):
                            st.info(f"💡 {current_ex['explication']}")
                        
                        st.session_state.quiz_index += 1
                        
                        if st.button("➡️ Question suivante"):
                            st.rerun()
                else:
                    st.text_area("Votre réponse", key=f"answer_{idx}", height=100)
                    
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        if st.button("💡 Voir la solution", key=f"show_sol_{idx}"):
                            st.success(f"**Solution :** {current_ex.get('solution', 'N/A')}")
                            if current_ex.get('explication'):
                                st.info(f"**Explication :** {current_ex['explication']}")
                    
                    with col2:
                        if st.button("➡️ Question suivante", key=f"next_{idx}"):
                            st.session_state.quiz_index += 1
                            st.rerun()
            
            else:
                # Quiz terminé
                st.success("🎉 Quiz terminé !")
                score = st.session_state.quiz_score
                total = len(quiz_ex)
                percentage = (score / total * 100) if total > 0 else 0
                
                st.markdown(f"### Résultat : {score}/{total} ({percentage:.0f}%)")
                
                if percentage >= 80:
                    st.balloons()
                    st.success("🏆 Excellent travail ! Vous maîtrisez bien le sujet !")
                elif percentage >= 60:
                    st.info("👍 Bon travail ! Continuez à vous entraîner.")
                else:
                    st.warning("💪 N'hésitez pas à revoir les cours et réessayer !")
                
                if st.button("🔄 Refaire un quiz"):
                    st.session_state.quiz_active = False
                    st.rerun()

with tab3:
    st.markdown("### 📊 Mes Statistiques")
    
    completed = len(st.session_state.get('completed_exercises', set()))
    total_available = len(all_exercises)
    
    col1, col2, col3 = st.columns(3)
    
    col1.metric("✅ Exercices Compris", completed)
    col2.metric("📚 Total Disponible", total_available)
    col3.metric("📈 Progression", f"{(completed/total_available*100):.0f}%" if total_available > 0 else "0%")
    
    st.markdown("---")
    
    if completed > 0:
        st.markdown("#### 🎯 Exercices que vous avez compris")
        completed_ids = st.session_state.get('completed_exercises', set())
        completed_ex = [ex for ex in all_exercises if ex['id'] in completed_ids]
        
        # Grouper par matière
        by_matiere = {}
        for ex in completed_ex:
            mat = ex['matiere']
            if mat not in by_matiere:
                by_matiere[mat] = []
            by_matiere[mat].append(ex)
        
        for matiere, exercises in by_matiere.items():
            st.markdown(f"**{matiere}** : {len(exercises)} exercice(s)")
    else:
        st.info("Commencez à marquer des exercices comme 'Compris' pour voir vos statistiques !")
