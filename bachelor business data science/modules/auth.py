"""
Module d'authentification pour UCO Data Science Hub
Gestion des connexions professeur/étudiant
"""

import streamlit as st
from modules.database import get_user_by_username, verify_password, create_user, hash_password

def init_session_state():
    """Initialise les variables de session"""
    if 'logged_in' not in st.session_state:
        st.session_state.logged_in = False
    if 'user' not in st.session_state:
        st.session_state.user = None
    if 'user_role' not in st.session_state:
        st.session_state.user_role = None

def login_page():
    """Affiche la page de connexion"""
    st.markdown('<h1 class="main-header">🎓 UCO Data Science Hub</h1>', unsafe_allow_html=True)
    st.markdown('<p class="subtitle">Connectez-vous pour accéder à la plateforme</p>', unsafe_allow_html=True)
    
    tab1, tab2 = st.tabs(["🔐 Connexion", "📝 Inscription"])
    
    with tab1:
        st.markdown("### Connexion")
        
        username = st.text_input("Nom d'utilisateur", key="login_username")
        password = st.text_input("Mot de passe", type="password", key="login_password")
        
        col1, col2, col3 = st.columns([1, 1, 1])
        
        with col2:
            if st.button("Se connecter", type="primary", use_container_width=True):
                if username and password:
                    user = get_user_by_username(username)
                    
                    if user and verify_password(password, user['password_hash']):
                        st.session_state.logged_in = True
                        st.session_state.user = user
                        st.session_state.user_role = user['role']
                        st.success(f"✅ Bienvenue {user['full_name']} !")
                        st.rerun()
                    else:
                        st.error("❌ Identifiants incorrects")
                else:
                    st.warning("⚠️ Veuillez remplir tous les champs")
    
    with tab2:
        st.markdown("### Créer un compte")
        
        role = st.radio("Je suis :", ["Étudiant", "Professeur"])
        
        full_name = st.text_input("Nom complet", key="signup_name")
        email = st.text_input("Email", key="signup_email")
        username_new = st.text_input("Nom d'utilisateur", key="signup_username")
        password_new = st.text_input("Mot de passe", type="password", key="signup_password")
        password_confirm = st.text_input("Confirmer mot de passe", type="password", key="signup_confirm")
        
        col1, col2, col3 = st.columns([1, 1, 1])
        
        with col2:
            if st.button("S'inscrire", type="primary", use_container_width=True):
                if not (full_name and email and username_new and password_new and password_confirm):
                    st.error("❌ Veuillez remplir tous les champs")
                elif password_new != password_confirm:
                    st.error("❌ Les mots de passe ne correspondent pas")
                elif len(password_new) < 6:
                    st.error("❌ Le mot de passe doit contenir au moins 6 caractères")
                else:
                    # Vérifier si l'utilisateur existe déjà
                    existing_user = get_user_by_username(username_new)
                    if existing_user:
                        st.error("❌ Ce nom d'utilisateur existe déjà")
                    else:
                        # Créer l'utilisateur
                        user_role = "professeur" if role == "Professeur" else "étudiant"
                        
                        try:
                            create_user(
                                username=username_new,
                                email=email,
                                password=password_new,
                                role=user_role,
                                full_name=full_name
                            )
                            st.success("✅ Compte créé avec succès ! Vous pouvez maintenant vous connecter.")
                            st.balloons()
                        except Exception as e:
                            st.error(f"❌ Erreur lors de la création du compte : {e}")

def logout():
    """Déconnexion de l'utilisateur"""
    st.session_state.logged_in = False
    st.session_state.user = None
    st.session_state.user_role = None
    st.rerun()

def show_user_info():
    """Affiche les informations de l'utilisateur connecté dans la sidebar"""
    if st.session_state.logged_in and st.session_state.user:
        st.sidebar.markdown("---")
        st.sidebar.markdown("### 👤 Connecté en tant que")
        st.sidebar.markdown(f"**{st.session_state.user['full_name']}**")
        
        role_icon = "👨‍🏫" if st.session_state.user_role == "professeur" else "🎓"
        role_label = "Professeur" if st.session_state.user_role == "professeur" else "Étudiant"
        st.sidebar.markdown(f"{role_icon} {role_label}")
        
        if st.sidebar.button("🚪 Se déconnecter", use_container_width=True):
            logout()

def is_professor():
    """Vérifie si l'utilisateur est un professeur"""
    return st.session_state.logged_in and st.session_state.user_role == "professeur"

def is_student():
    """Vérifie si l'utilisateur est un étudiant"""
    return st.session_state.logged_in and st.session_state.user_role == "étudiant"

def require_login(func):
    """Décorateur pour exiger une connexion"""
    def wrapper(*args, **kwargs):
        if not st.session_state.logged_in:
            st.warning("⚠️ Vous devez être connecté pour accéder à cette page")
            st.stop()
        return func(*args, **kwargs)
    return wrapper

def require_professor(func):
    """Décorateur pour exiger le rôle professeur"""
    def wrapper(*args, **kwargs):
        if not is_professor():
            st.error("❌ Cette page est réservée aux professeurs")
            st.stop()
        return func(*args, **kwargs)
    return wrapper

def require_student(func):
    """Décorateur pour exiger le rôle étudiant"""
    def wrapper(*args, **kwargs):
        if not is_student():
            st.error("❌ Cette page est réservée aux étudiants")
            st.stop()
        return func(*args, **kwargs)
    return wrapper
