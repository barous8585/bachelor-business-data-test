import streamlit as st
import sys
from pathlib import Path

# Configuration de la page
st.set_page_config(
    page_title="UCO Data Science Hub",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Ajouter le répertoire au path
sys.path.insert(0, str(Path(__file__).parent))

# Importer le module d'authentification
from modules.auth import init_session_state, login_page, show_user_info, is_professor, is_student

# Initialiser la session
init_session_state()

# CSS personnalisé
def load_custom_css():
    st.markdown("""
    <style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        text-align: center;
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        padding: 1rem 0;
    }
    .subtitle {
        text-align: center;
        color: #666;
        font-size: 1.2rem;
        margin-bottom: 2rem;
    }
    .tool-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.5rem;
        border-radius: 10px;
        color: white;
        margin: 1rem 0;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }
    .tool-card h3 {
        color: white;
        margin-top: 0;
    }
    .stat-box {
        background: #f0f2f6;
        padding: 1rem;
        border-radius: 8px;
        text-align: center;
        margin: 0.5rem 0;
    }
    .stat-number {
        font-size: 2rem;
        font-weight: bold;
        color: #667eea;
    }
    .stat-label {
        color: #666;
        font-size: 0.9rem;
    }
    </style>
    """, unsafe_allow_html=True)

load_custom_css()

# Si pas connecté, afficher la page de connexion
if not st.session_state.logged_in:
    login_page()
    st.stop()

# Afficher les infos utilisateur dans la sidebar
show_user_info()

# Titre principal
st.markdown('<h1 class="main-header">🎓 UCO Data Science Hub</h1>', unsafe_allow_html=True)

# Navigation conditionnelle selon le rôle
st.sidebar.title("🧭 Navigation")
st.sidebar.markdown("---")

# Menu pour les PROFESSEURS
if is_professor():
    st.markdown('<p class="subtitle">Espace Professeur</p>', unsafe_allow_html=True)
    
    page = st.sidebar.radio(
        "Mes Outils :",
        [
            "🏠 Tableau de Bord",
            "📤 Gérer Mes Cours",
            "👥 Mes Étudiants",
            "📊 Statistiques Classe",
            "🎯 Suivi des Exercices"
        ]
    )

# Menu pour les ÉTUDIANTS
elif is_student():
    st.markdown('<p class="subtitle">Espace Étudiant</p>', unsafe_allow_html=True)
    
    page = st.sidebar.radio(
        "Mes Outils :",
        [
            "🏠 Accueil",
            "🤖 Assistant IA",
            "🔍 Recherche Intelligente",
            "📚 Mes Cours",
            "🎯 Mes Exercices",
            "📊 Statistiques & Probabilités",
            "💻 Assistant Code & Debug",
            "📈 Cas Business Data Science",
            "📁 Gestionnaire de Projets",
            "📚 Planificateur de Révisions",
            "🔗 Bibliothèque de Ressources",
            "🎤 Simulateur d'Entretiens",
            "💼 Portfolio Generator",
            "🤝 Forum d'Entraide",
            "🎲 Générateur de Datasets"
        ]
    )

st.sidebar.markdown("---")
st.sidebar.info("**Bachelor Business Data Science**\n\nUniversité Catholique de l'Ouest - Angers")

# ========== PAGES PROFESSEUR ==========
if is_professor():
    
    if page == "🏠 Tableau de Bord":
        from modules.database import get_courses, get_exercises, get_database_stats
        
        st.header("📊 Tableau de Bord Professeur")
        
        # Récupérer mes cours
        all_courses = get_courses()
        my_courses = [c for c in all_courses if c.get('prof_name') == st.session_state.user['full_name']]
        
        # Statistiques
        col1, col2, col3, col4 = st.columns(4)
        
        col1.metric("📚 Mes Cours", len(my_courses))
        
        total_exercises = sum([c.get('nb_exercises_generated', 0) for c in my_courses])
        col2.metric("🎯 Exercices Générés", total_exercises)
        
        # Compter les étudiants (simulé pour l'instant)
        col3.metric("👥 Étudiants", "12")
        
        col4.metric("📈 Taux Complétion", "78%")
        
        st.markdown("---")
        
        # Derniers cours
        st.subheader("📚 Mes Derniers Cours")
        if my_courses:
            for course in my_courses[:5]:
                with st.expander(f"📖 {course['chapitre']} - {course['matiere']}"):
                    st.markdown(f"**Date :** {course.get('date_upload', '')[:10]}")
                    st.markdown(f"**Niveau :** {course['niveau']}")
                    st.markdown(f"**Exercices générés :** {course.get('nb_exercises_generated', 0)}")
        else:
            st.info("Vous n'avez pas encore uploadé de cours. Allez dans 'Gérer Mes Cours' pour commencer !")
    
    elif page == "📤 Gérer Mes Cours":
        with open("modules/teacher_space.py", 'r', encoding='utf-8') as f:
            exec(f.read(), globals())
    
    elif page == "👥 Mes Étudiants":
        from modules.professor_students import show_professor_students
        show_professor_students()
    
    elif page == "📊 Statistiques Classe":
        from modules.professor_statistics import show_class_statistics
        show_class_statistics()
    
    elif page == "🎯 Suivi des Exercices":
        from modules.professor_exercises import show_exercise_tracking
        show_exercise_tracking()

# ========== PAGES ÉTUDIANT ==========
elif is_student():
    
    if page == "🏠 Accueil":
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.markdown('<div class="stat-box"><div class="stat-number">12</div><div class="stat-label">Outils disponibles</div></div>', unsafe_allow_html=True)
        
        with col2:
            st.markdown('<div class="stat-box"><div class="stat-number">3</div><div class="stat-label">Années de formation</div></div>', unsafe_allow_html=True)
        
        with col3:
            st.markdown('<div class="stat-box"><div class="stat-number">∞</div><div class="stat-label">Possibilités</div></div>', unsafe_allow_html=True)
        
        st.markdown("---")
        st.markdown("## 📚 Outils d'Apprentissage")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.markdown("""
            <div class="tool-card">
                <h3>📚 Mes Cours</h3>
                <p>Accédez aux cours uploadés par vos professeurs et téléchargez des exercices personnalisés</p>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            st.markdown("""
            <div class="tool-card">
                <h3>📊 Statistiques & Probas</h3>
                <p>Visualisations interactives, calculateurs de tests, exercices corrigés</p>
            </div>
            """, unsafe_allow_html=True)
        
        with col3:
            st.markdown("""
            <div class="tool-card">
                <h3>💻 Assistant Code</h3>
                <p>Débogage Python/SQL, snippets, explications d'erreurs</p>
            </div>
            """, unsafe_allow_html=True)
        
        st.success("👈 **Utilisez le menu latéral pour accéder aux différents outils**")
    
    elif page == "🤖 Assistant IA":
        from modules.ai_chatbot import show_chatbot
        show_chatbot()
    
    elif page == "🔍 Recherche Intelligente":
        from modules.intelligent_search import show_search_interface
        show_search_interface()
    
    elif page == "📚 Mes Cours":
        # Nouveau module pour les étudiants
        with open("modules/student_courses.py", 'r', encoding='utf-8') as f:
            exec(f.read(), globals())
    
    elif page == "🎯 Mes Exercices":
        # Nouveau module pour les exercices étudiants
        with open("modules/student_exercises.py", 'r', encoding='utf-8') as f:
            exec(f.read(), globals())
    
    else:
        # Mapping des autres pages
        module_map = {
            "📊 Statistiques & Probabilités": "modules/stats_proba.py",
            "💻 Assistant Code & Debug": "modules/code_assistant.py",
            "📈 Cas Business Data Science": "modules/business_cases.py",
            "📁 Gestionnaire de Projets": "modules/project_manager.py",
            "📚 Planificateur de Révisions": "modules/revision_planner.py",
            "🔗 Bibliothèque de Ressources": "modules/resources_library.py",
            "🎤 Simulateur d'Entretiens": "modules/interview_simulator.py",
            "💼 Portfolio Generator": "modules/portfolio_generator.py",
            "🤝 Forum d'Entraide": "modules/forum.py",
            "🎲 Générateur de Datasets": "modules/dataset_generator.py"
        }
        
        module_path = module_map.get(page)
        if module_path and Path(module_path).exists():
            with open(module_path, 'r', encoding='utf-8') as f:
                exec(f.read(), globals())
        else:
            st.error(f"Module non trouvé : {module_path}")
