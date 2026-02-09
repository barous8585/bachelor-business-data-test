"""
Module Statistiques Classe pour les professeurs
Affiche des graphiques et analyses de la classe
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from modules.database import (
    get_class_statistics,
    get_exercises_by_subject,
    get_student_performance_by_subject,
    get_recent_student_activity,
    get_courses_by_professor
)


def show_class_statistics():
    """Affiche les statistiques de classe pour un professeur"""
    
    st.title("📊 Statistiques de la Classe")
    st.markdown("---")
    
    # Récupérer l'ID du professeur
    professor_id = st.session_state.user['id']
    
    # Récupérer les statistiques globales
    stats = get_class_statistics(professor_id)
    
    # Vérifier si le professeur a des données
    if stats['total_students'] == 0:
        st.info("📭 Aucune donnée disponible pour le moment.")
        st.markdown("""
        ### 💡 Comment obtenir des statistiques ?
        
        1. Uploadez des cours
        2. Les étudiants génèrent des exercices
        3. Les statistiques apparaîtront ici
        """)
        return
    
    # ========== MÉTRIQUES GLOBALES ==========
    st.subheader("📈 Vue d'ensemble")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            label="👥 Étudiants Actifs",
            value=stats['total_students']
        )
    
    with col2:
        st.metric(
            label="📝 Exercices Générés",
            value=stats['total_exercises']
        )
    
    with col3:
        st.metric(
            label="✅ Taux de Complétion",
            value=f"{stats['completion_rate']}%"
        )
    
    with col4:
        st.metric(
            label="📊 Score Moyen",
            value=f"{stats['avg_score']}%"
        )
    
    st.markdown("---")
    
    # ========== ONGLETS ==========
    tab1, tab2, tab3, tab4 = st.tabs([
        "📚 Par Matière",
        "👥 Performance Étudiants",
        "🕒 Activité Récente",
        "📋 Mes Cours"
    ])
    
    with tab1:
        show_subject_statistics(professor_id)
    
    with tab2:
        show_student_performance(professor_id)
    
    with tab3:
        show_recent_activity(professor_id)
    
    with tab4:
        show_courses_overview(professor_id)


def show_subject_statistics(professor_id):
    """Affiche les statistiques par matière"""
    
    st.markdown("### 📚 Répartition par Matière")
    
    # Récupérer les données
    exercises_data = get_exercises_by_subject(professor_id)
    
    if not exercises_data:
        st.info("Aucun exercice généré pour le moment.")
        return
    
    # Créer un DataFrame
    df = pd.DataFrame(exercises_data)
    
    # Graphique 1 : Nombre d'exercices par matière
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### 📊 Nombre d'Exercices")
        fig1 = px.bar(
            df,
            x='subject',
            y='count',
            color='subject',
            labels={'subject': 'Matière', 'count': 'Nombre d\'exercices'},
            title=""
        )
        fig1.update_layout(showlegend=False, height=400)
        st.plotly_chart(fig1, use_container_width=True)
    
    with col2:
        st.markdown("#### ✅ Taux de Complétion")
        fig2 = px.bar(
            df,
            x='subject',
            y='completion_rate',
            color='completion_rate',
            color_continuous_scale='RdYlGn',
            labels={'subject': 'Matière', 'completion_rate': 'Taux (%)'},
            title=""
        )
        fig2.update_layout(showlegend=False, height=400)
        st.plotly_chart(fig2, use_container_width=True)
    
    # Tableau récapitulatif
    st.markdown("#### 📋 Détails")
    df_display = df.copy()
    df_display['completion_rate'] = df_display['completion_rate'].apply(lambda x: f"{x:.1f}%")
    df_display.columns = ['Matière', 'Nombre d\'exercices', 'Taux de complétion']
    st.dataframe(df_display, use_container_width=True, hide_index=True)


def show_student_performance(professor_id):
    """Affiche la performance des étudiants par matière"""
    
    st.markdown("### 👥 Performance par Matière")
    
    # Récupérer les données
    performance_data = get_student_performance_by_subject(professor_id)
    
    if not performance_data:
        st.info("Aucune donnée de performance disponible.")
        return
    
    # Créer un DataFrame
    df = pd.DataFrame(performance_data)
    df['avg_score'] = df['avg_score'].fillna(0)
    
    # Graphique : Score moyen par matière
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### 📊 Score Moyen par Matière")
        fig = px.bar(
            df,
            x='subject',
            y='avg_score',
            color='avg_score',
            color_continuous_scale='Viridis',
            labels={'subject': 'Matière', 'avg_score': 'Score moyen (%)'},
            title=""
        )
        fig.update_layout(showlegend=False, height=400)
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.markdown("#### 👥 Nombre d'Étudiants")
        fig2 = px.pie(
            df,
            values='students_count',
            names='subject',
            title="",
            hole=0.4
        )
        fig2.update_layout(height=400)
        st.plotly_chart(fig2, use_container_width=True)
    
    # Tableau détaillé
    st.markdown("#### 📋 Détails par Matière")
    
    df_display = df.copy()
    df_display['avg_score'] = df_display['avg_score'].apply(lambda x: f"{x:.1f}%")
    df_display['completion_rate'] = (df_display['completed_count'] / df_display['total_attempts'] * 100).apply(lambda x: f"{x:.1f}%")
    
    df_display = df_display[[
        'subject', 
        'students_count', 
        'avg_score', 
        'completed_count', 
        'total_attempts',
        'completion_rate'
    ]]
    
    df_display.columns = [
        'Matière',
        'Étudiants',
        'Score Moyen',
        'Exercices Complétés',
        'Tentatives Totales',
        'Taux de Complétion'
    ]
    
    st.dataframe(df_display, use_container_width=True, hide_index=True)


def show_recent_activity(professor_id):
    """Affiche l'activité récente des étudiants"""
    
    st.markdown("### 🕒 Activité Récente")
    
    # Choix du nombre d'activités
    limit = st.slider("Nombre d'activités à afficher", 5, 50, 15, 5)
    
    # Récupérer les activités
    activities = get_recent_student_activity(professor_id, limit)
    
    if not activities:
        st.info("Aucune activité récente.")
        return
    
    # Afficher chaque activité
    for activity in activities:
        col1, col2, col3, col4 = st.columns([3, 2, 1, 2])
        
        with col1:
            st.write(f"👤 **{activity.get('student_name', 'N/A')}**")
        
        with col2:
            st.write(f"📝 {activity.get('exercise_title', 'N/A')}")
        
        with col3:
            status = "✅" if activity.get('completed') else "⏳"
            score = activity.get('score')
            score_text = f"{score:.1f}%" if score else "N/A"
            st.write(f"{status} {score_text}")
        
        with col4:
            try:
                from datetime import datetime
                last_attempt = activity.get('last_attempt')
                if last_attempt:
                    date_obj = datetime.fromisoformat(last_attempt)
                    st.write(f"🕒 {date_obj.strftime('%d/%m à %H:%M')}")
            except:
                st.write("🕒 N/A")
        
        st.markdown("---")


def show_courses_overview(professor_id):
    """Affiche un aperçu des cours du professeur"""
    
    st.markdown("### 📋 Mes Cours")
    
    # Récupérer les cours
    courses = get_courses_by_professor(professor_id)
    
    if not courses:
        st.info("Vous n'avez pas encore créé de cours.")
        return
    
    # Statistiques des cours
    total_courses = len(courses)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.metric("📚 Nombre de cours", total_courses)
    
    with col2:
        subjects = list(set([c.get('matiere', 'N/A') for c in courses]))
        st.metric("📊 Matières différentes", len(subjects))
    
    st.markdown("---")
    
    # Liste des cours
    for course in courses:
        with st.expander(f"📖 **{course.get('chapitre', 'Sans titre')}**"):
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.markdown("**📚 Matière**")
                st.write(course.get('matiere', 'N/A'))
            
            with col2:
                st.markdown("**📊 Niveau**")
                st.write(course.get('niveau', 'N/A'))
            
            with col3:
                st.markdown("**📅 Créé le**")
                created_at = course.get('date_upload', 'N/A')
                try:
                    from datetime import datetime
                    date_obj = datetime.fromisoformat(created_at)
                    st.write(date_obj.strftime('%d/%m/%Y'))
                except:
                    st.write(created_at)
            
            # Mots-clés
            keywords = course.get('keywords', '')
            if keywords:
                st.markdown("**🏷️ Mots-clés**")
                st.write(keywords)


if __name__ == "__main__":
    show_class_statistics()
