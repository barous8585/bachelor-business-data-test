"""
Module Mes Étudiants pour les professeurs
Affiche la liste des étudiants et leur progression
"""

import streamlit as st
from datetime import datetime
from modules.database import (
    get_students_by_professor,
    get_student_progress_summary,
    get_student_exercises_detail
)


def show_professor_students():
    """Affiche la page Mes Étudiants pour les professeurs"""
    
    st.title("👥 Mes Étudiants")
    st.markdown("---")
    
    # Récupérer l'ID du professeur
    professor_id = st.session_state.user['id']
    
    # Récupérer la liste des étudiants
    students = get_students_by_professor(professor_id)
    
    if not students:
        st.info("📭 Aucun étudiant n'a encore travaillé sur vos cours.")
        st.markdown("""
        ### 💡 Comment avoir des étudiants ?
        
        1. Uploadez des cours dans **📤 Gérer Mes Cours**
        2. Les étudiants verront vos cours dans leur espace
        3. Quand ils génèrent des exercices, ils apparaîtront ici
        """)
        return
    
    # Statistiques globales
    st.subheader(f"📊 {len(students)} étudiant(s) actif(s)")
    st.markdown("---")
    
    # Onglets
    tab1, tab2 = st.tabs(["📋 Liste des Étudiants", "🔍 Détail d'un Étudiant"])
    
    with tab1:
        show_students_list(students, professor_id)
    
    with tab2:
        show_student_detail(students, professor_id)


def show_students_list(students, professor_id):
    """Affiche la liste des étudiants avec leur progression"""
    
    st.markdown("### 📝 Tous mes étudiants")
    
    # Filtres
    col1, col2 = st.columns([2, 1])
    
    with col1:
        search = st.text_input("🔍 Rechercher un étudiant", placeholder="Nom, email...")
    
    with col2:
        sort_by = st.selectbox("Trier par", ["Nom (A-Z)", "Progression ↓", "Activité récente"])
    
    # Filtrer les étudiants
    filtered_students = students
    if search:
        search_lower = search.lower()
        filtered_students = [
            s for s in students 
            if search_lower in s.get('full_name', '').lower() 
            or search_lower in s.get('email', '').lower()
            or search_lower in s.get('username', '').lower()
        ]
    
    if not filtered_students:
        st.warning("Aucun étudiant trouvé avec ces critères.")
        return
    
    # Afficher chaque étudiant
    for student in filtered_students:
        # Récupérer la progression
        progress = get_student_progress_summary(student['id'], professor_id)
        
        with st.expander(f"👤 **{student.get('full_name', 'N/A')}** ({student.get('username', 'N/A')})"):
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.markdown("**📧 Email**")
                st.write(student.get('email', 'N/A'))
            
            with col2:
                st.markdown("**🎓 Promotion**")
                st.write(student.get('promo', 'N/A'))
            
            with col3:
                total = progress.get('total_exercises', 0)
                completed = progress.get('completed_exercises', 0)
                st.markdown("**✅ Exercices**")
                st.write(f"{completed}/{total}")
            
            with col4:
                avg_score = progress.get('avg_score', 0)
                st.markdown("**📊 Score Moyen**")
                st.write(f"{avg_score:.1f}%")
            
            # Barre de progression
            if total > 0:
                completion_rate = (completed / total) * 100
                st.progress(completion_rate / 100)
                st.caption(f"Progression : {completion_rate:.1f}%")
            
            # Dernière activité
            last_activity = progress.get('last_activity')
            if last_activity:
                try:
                    last_date = datetime.fromisoformat(last_activity)
                    st.caption(f"🕒 Dernière activité : {last_date.strftime('%d/%m/%Y à %H:%M')}")
                except:
                    st.caption(f"🕒 Dernière activité : {last_activity}")


def show_student_detail(students, professor_id):
    """Affiche le détail d'un étudiant spécifique"""
    
    if not students:
        st.info("Aucun étudiant à afficher")
        return
    
    # Sélection de l'étudiant
    student_names = [f"{s.get('full_name', 'N/A')} ({s.get('username', 'N/A')})" for s in students]
    selected_name = st.selectbox("👤 Choisir un étudiant", student_names)
    
    # Trouver l'étudiant sélectionné
    selected_index = student_names.index(selected_name)
    student = students[selected_index]
    
    st.markdown("---")
    
    # Informations de l'étudiant
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("### 📋 Informations")
        st.write(f"**Nom :** {student.get('full_name', 'N/A')}")
        st.write(f"**Username :** {student.get('username', 'N/A')}")
        st.write(f"**Email :** {student.get('email', 'N/A')}")
        st.write(f"**Promotion :** {student.get('promo', 'N/A')}")
    
    # Statistiques
    progress = get_student_progress_summary(student['id'], professor_id)
    
    with col2:
        st.markdown("### 📊 Statistiques")
        total = progress.get('total_exercises', 0)
        completed = progress.get('completed_exercises', 0)
        st.metric("Exercices réalisés", f"{completed}/{total}")
        
        if total > 0:
            completion_rate = (completed / total) * 100
            st.metric("Taux de complétion", f"{completion_rate:.1f}%")
    
    with col3:
        st.markdown("### 🎯 Performance")
        avg_score = progress.get('avg_score', 0)
        st.metric("Score moyen", f"{avg_score:.1f}%")
        
        attempts = progress.get('total_attempts', 0)
        st.metric("Tentatives totales", attempts)
    
    st.markdown("---")
    
    # Détail des exercices
    st.markdown("### 📝 Exercices Réalisés")
    
    exercises = get_student_exercises_detail(student['id'], professor_id)
    
    if not exercises:
        st.info("Cet étudiant n'a pas encore réalisé d'exercices.")
        return
    
    # Filtrer par matière
    subjects = list(set([ex.get('subject', 'N/A') for ex in exercises]))
    selected_subject = st.selectbox("📚 Filtrer par matière", ["Toutes"] + subjects)
    
    # Appliquer le filtre
    if selected_subject != "Toutes":
        exercises = [ex for ex in exercises if ex.get('subject') == selected_subject]
    
    # Afficher les exercices dans un tableau
    for ex in exercises:
        status_icon = "✅" if ex.get('completed') else "⏳"
        score_text = f"{ex.get('score', 0):.1f}%" if ex.get('score') else "N/A"
        
        col1, col2, col3, col4, col5 = st.columns([3, 2, 1, 1, 1])
        
        with col1:
            st.write(f"{status_icon} **{ex.get('title', 'Sans titre')}**")
            st.caption(f"Cours : {ex.get('course_title', 'N/A')}")
        
        with col2:
            st.write(f"📚 {ex.get('subject', 'N/A')}")
        
        with col3:
            difficulty = ex.get('difficulty', 'N/A')
            difficulty_emoji = {"Facile": "🟢", "Moyen": "🟡", "Difficile": "🔴"}.get(difficulty, "⚪")
            st.write(f"{difficulty_emoji} {difficulty}")
        
        with col4:
            st.write(f"📊 {score_text}")
        
        with col5:
            st.write(f"🔄 {ex.get('attempts', 0)}")
        
        st.markdown("---")


if __name__ == "__main__":
    # Test de la page
    show_professor_students()
