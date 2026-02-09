"""
Module Suivi des Exercices pour les professeurs
Permet de suivre quels exercices ont été réalisés et identifier les difficultés
"""

import streamlit as st
import pandas as pd
from datetime import datetime
from modules.database import (
    get_exercises_by_course,
    get_student_progress_summary,
    get_students_by_professor,
    get_courses_by_professor
)


def show_exercise_tracking():
    """Affiche le suivi des exercices"""
    
    st.title("🎯 Suivi des Exercices")
    st.markdown("---")
    
    # Récupérer l'ID du professeur
    professor_id = st.session_state.user['id']
    
    # Récupérer les cours du professeur
    courses = get_courses_by_professor(professor_id)
    
    if not courses:
        st.info("📭 Vous n'avez pas encore créé de cours.")
        st.markdown("""
        ### 💡 Pour commencer :
        
        1. Allez dans **📤 Gérer Mes Cours**
        2. Uploadez un cours
        3. Les exercices générés apparaîtront ici
        """)
        return
    
    # Onglets
    tab1, tab2, tab3 = st.tabs([
        "📚 Par Cours",
        "📊 Exercices Difficiles",
        "🎯 Recommandations"
    ])
    
    with tab1:
        show_exercises_by_course(courses, professor_id)
    
    with tab2:
        show_difficult_exercises(professor_id)
    
    with tab3:
        show_recommendations(professor_id)


def show_exercises_by_course(courses, professor_id):
    """Affiche les exercices groupés par cours"""
    
    st.markdown("### 📚 Exercices par Cours")
    
    # Sélection du cours
    course_titles = [f"{c.get('chapitre', 'Sans titre')} ({c.get('matiere', 'N/A')})" for c in courses]
    selected_course_title = st.selectbox("📖 Sélectionner un cours", course_titles)
    
    # Trouver le cours sélectionné
    selected_index = course_titles.index(selected_course_title)
    selected_course = courses[selected_index]
    
    st.markdown("---")
    
    # Informations du cours
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("**📚 Matière**")
        st.write(selected_course.get('matiere', 'N/A'))
    
    with col2:
        st.markdown("**📊 Niveau**")
        st.write(selected_course.get('niveau', 'N/A'))
    
    with col3:
        st.markdown("**📅 Créé le**")
        created_at = selected_course.get('date_upload', 'N/A')
        try:
            date_obj = datetime.fromisoformat(created_at)
            st.write(date_obj.strftime('%d/%m/%Y'))
        except:
            st.write(created_at)
    
    st.markdown("---")
    
    # Récupérer les exercices du cours
    exercises = get_exercises_by_course(selected_course['id'])
    
    if not exercises:
        st.info("Aucun exercice n'a encore été généré pour ce cours.")
        return
    
    st.markdown(f"### 📝 {len(exercises)} exercice(s) généré(s)")
    
    # Filtres
    col1, col2 = st.columns(2)
    
    with col1:
        filter_type = st.multiselect(
            "Type d'exercice",
            options=list(set([ex.get('exercise_type', 'N/A') for ex in exercises])),
            default=[]
        )
    
    with col2:
        filter_difficulty = st.multiselect(
            "Difficulté",
            options=["Facile", "Moyen", "Difficile"],
            default=[]
        )
    
    # Appliquer les filtres
    filtered_exercises = exercises
    if filter_type:
        filtered_exercises = [ex for ex in filtered_exercises if ex.get('exercise_type') in filter_type]
    if filter_difficulty:
        filtered_exercises = [ex for ex in filtered_exercises if ex.get('difficulty') in filter_difficulty]
    
    # Afficher les exercices
    for i, exercise in enumerate(filtered_exercises, 1):
        with st.expander(f"📝 Exercice {i} : {exercise.get('title', 'Sans titre')}"):
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.markdown("**📊 Type**")
                st.write(exercise.get('exercise_type', 'N/A'))
            
            with col2:
                st.markdown("**🎯 Difficulté**")
                difficulty = exercise.get('difficulty', 'N/A')
                difficulty_emoji = {"Facile": "🟢", "Moyen": "🟡", "Difficile": "🔴"}.get(difficulty, "⚪")
                st.write(f"{difficulty_emoji} {difficulty}")
            
            with col3:
                st.markdown("**📅 Créé le**")
                created = exercise.get('date_creation', 'N/A')
                try:
                    date_obj = datetime.fromisoformat(created)
                    st.write(date_obj.strftime('%d/%m/%Y'))
                except:
                    st.write(created)
            
            # Question
            st.markdown("**❓ Question**")
            st.write(exercise.get('question', 'Pas de question'))
            
            # Solution (masquée par défaut)
            if st.checkbox(f"Voir la solution #{i}", key=f"sol_{exercise['id']}"):
                st.markdown("**✅ Solution**")
                st.code(exercise.get('solution', 'Pas de solution'))
                
                explanation = exercise.get('explanation', '')
                if explanation:
                    st.markdown("**💡 Explication**")
                    st.info(explanation)


def show_difficult_exercises(professor_id):
    """Identifie les exercices qui posent problème aux étudiants"""
    
    st.markdown("### 📊 Exercices Difficiles")
    st.caption("Exercices avec un faible taux de réussite ou beaucoup de tentatives")
    
    # Récupérer tous les exercices avec leurs statistiques
    from modules.database import Database
    
    with Database() as db:
        db.execute("""
            SELECT 
                e.id,
                e.question as title,
                e.matiere as subject,
                e.difficulte as difficulty,
                e.type as exercise_type,
                c.chapitre as course_title,
                COUNT(DISTINCT sp.user_id) as students_count,
                AVG(sp.score) as avg_score,
                SUM(sp.attempts) as total_attempts,
                SUM(CASE WHEN sp.completed = 1 THEN 1 ELSE 0 END) as completed_count
            FROM exercises e
            JOIN courses c ON e.course_id = c.id
            LEFT JOIN student_progress sp ON e.id = sp.exercise_id
            WHERE c.prof_id = ?
            GROUP BY e.id
            HAVING students_count > 0
            ORDER BY avg_score ASC, total_attempts DESC
        """, (professor_id,))
        
        difficult_exercises = db.rows_to_dicts(db.fetchall())
    
    if not difficult_exercises:
        st.success("✅ Aucun exercice difficile identifié pour le moment.")
        return
    
    # Seuils pour définir un exercice "difficile"
    SCORE_THRESHOLD = 50  # Score moyen < 50%
    ATTEMPTS_THRESHOLD = 3  # Plus de 3 tentatives en moyenne
    
    # Filtrer les exercices difficiles
    really_difficult = [
        ex for ex in difficult_exercises 
        if (ex.get('avg_score', 100) < SCORE_THRESHOLD or 
            (ex.get('total_attempts', 0) / ex.get('students_count', 1)) > ATTEMPTS_THRESHOLD)
    ]
    
    if not really_difficult:
        st.success("✅ Tous les exercices sont bien maîtrisés par les étudiants !")
        return
    
    st.warning(f"⚠️ {len(really_difficult)} exercice(s) identifié(s) comme difficile(s)")
    
    # Afficher chaque exercice difficile
    for ex in really_difficult:
        avg_score = ex.get('avg_score', 0) or 0
        students_count = ex.get('students_count', 0)
        total_attempts = ex.get('total_attempts', 0)
        completed_count = ex.get('completed_count', 0)
        
        avg_attempts = total_attempts / students_count if students_count > 0 else 0
        completion_rate = (completed_count / students_count * 100) if students_count > 0 else 0
        
        with st.expander(f"🔴 **{ex.get('title', 'Sans titre')}** - Score moyen : {avg_score:.1f}%"):
            st.markdown(f"**📚 Cours :** {ex.get('course_title', 'N/A')}")
            st.markdown(f"**📊 Matière :** {ex.get('subject', 'N/A')}")
            st.markdown(f"**🎯 Difficulté :** {ex.get('difficulty', 'N/A')}")
            st.markdown(f"**📝 Type :** {ex.get('exercise_type', 'N/A')}")
            
            st.markdown("---")
            
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("👥 Étudiants", students_count)
            
            with col2:
                st.metric("📊 Score Moyen", f"{avg_score:.1f}%")
            
            with col3:
                st.metric("🔄 Tentatives/étudiant", f"{avg_attempts:.1f}")
            
            with col4:
                st.metric("✅ Taux de complétion", f"{completion_rate:.1f}%")
            
            # Suggestions
            st.markdown("**💡 Suggestions :**")
            
            if avg_score < 30:
                st.error("⚠️ Score très faible - Envisager de revoir le cours ou simplifier l'exercice")
            elif avg_score < 50:
                st.warning("⚠️ Score faible - Peut-être ajouter des explications supplémentaires")
            
            if avg_attempts > 5:
                st.warning("⚠️ Beaucoup de tentatives - L'exercice est peut-être trop complexe")


def show_recommendations(professor_id):
    """Génère des recommandations pour améliorer l'apprentissage"""
    
    st.markdown("### 🎯 Recommandations")
    
    # Récupérer les étudiants
    students = get_students_by_professor(professor_id)
    
    if not students:
        st.info("Aucune donnée disponible pour générer des recommandations.")
        return
    
    recommendations = []
    
    # Analyser chaque étudiant
    for student in students:
        progress = get_student_progress_summary(student['id'], professor_id)
        
        total = progress.get('total_exercises', 0)
        completed = progress.get('completed_exercises', 0)
        avg_score = progress.get('avg_score', 0)
        
        if total > 0:
            completion_rate = (completed / total) * 100
            
            # Recommandations basées sur les performances
            if completion_rate < 30:
                recommendations.append({
                    'type': 'danger',
                    'student': student.get('full_name', 'N/A'),
                    'message': f"Très peu d'exercices complétés ({completion_rate:.0f}%) - Contacter l'étudiant"
                })
            elif avg_score < 40:
                recommendations.append({
                    'type': 'warning',
                    'student': student.get('full_name', 'N/A'),
                    'message': f"Score faible ({avg_score:.0f}%) - Proposer un soutien individuel"
                })
            elif avg_score > 85 and completion_rate > 80:
                recommendations.append({
                    'type': 'success',
                    'student': student.get('full_name', 'N/A'),
                    'message': f"Excellents résultats ! ({avg_score:.0f}%) - Proposer des exercices avancés"
                })
    
    if not recommendations:
        st.success("✅ Tous les étudiants progressent normalement !")
        return
    
    # Afficher les recommandations par type
    st.markdown("#### 🔴 Priorités")
    danger_recs = [r for r in recommendations if r['type'] == 'danger']
    for rec in danger_recs:
        st.error(f"**{rec['student']}** : {rec['message']}")
    
    st.markdown("#### 🟡 À surveiller")
    warning_recs = [r for r in recommendations if r['type'] == 'warning']
    for rec in warning_recs:
        st.warning(f"**{rec['student']}** : {rec['message']}")
    
    st.markdown("#### 🟢 Excellents élèves")
    success_recs = [r for r in recommendations if r['type'] == 'success']
    for rec in success_recs:
        st.success(f"**{rec['student']}** : {rec['message']}")


if __name__ == "__main__":
    show_exercise_tracking()
