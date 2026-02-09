"""
Module Chatbot IA Assistant Personnel
Interface de conversation avec Gemini pour aide contextuelle
"""

import streamlit as st
from datetime import datetime
from modules.ai_generator import call_gemini_api
from modules.database import get_courses, get_exercises


def init_chat_session():
    """Initialise la session de chat"""
    if 'chat_history' not in st.session_state:
        st.session_state.chat_history = []
    
    if 'chat_context' not in st.session_state:
        st.session_state.chat_context = {
            'user_name': st.session_state.user.get('full_name', 'Étudiant'),
            'user_role': st.session_state.user.get('role', 'étudiant'),
            'promo': st.session_state.user.get('promo', 'N/A')
        }


def get_ai_response(user_message: str, include_context: bool = True) -> str:
    """
    Obtient une réponse de l'IA
    
    Args:
        user_message: Message de l'utilisateur
        include_context: Inclure le contexte de l'application
    
    Returns:
        Réponse de l'IA
    """
    
    # Construire le contexte
    context_parts = []
    
    if include_context:
        # Informations utilisateur
        context_parts.append(f"""
Tu es un assistant pédagogique IA pour la plateforme UCO Data Science Hub.

Utilisateur :
- Nom : {st.session_state.chat_context['user_name']}
- Rôle : {st.session_state.chat_context['user_role']}
- Promotion : {st.session_state.chat_context['promo']}
""")
        
        # Si c'est un étudiant, ajouter des infos sur les cours disponibles
        if st.session_state.chat_context['user_role'] == 'étudiant':
            try:
                courses = get_courses()
                if courses:
                    subjects = list(set([c.get('subject', '') for c in courses[:5]]))
                    context_parts.append(f"""
Cours disponibles (aperçu) : {', '.join(subjects)}
""")
            except:
                pass
    
    # Ajouter l'historique récent (3 derniers échanges)
    if st.session_state.chat_history:
        recent_history = st.session_state.chat_history[-6:]  # 3 échanges = 6 messages
        history_text = "\n".join([
            f"{'Utilisateur' if msg['role'] == 'user' else 'Assistant'}: {msg['content']}"
            for msg in recent_history
        ])
        context_parts.append(f"""
Historique récent :
{history_text}
""")
    
    # Construire le prompt complet
    full_prompt = "\n".join(context_parts) + f"""

Message actuel de l'utilisateur :
{user_message}

Réponds de manière claire, pédagogique et encourageante. 
Si la question concerne un sujet technique (maths, stats, code), donne des explications détaillées avec des exemples.
Si la question concerne la plateforme, guide l'utilisateur vers les bonnes fonctionnalités.
"""
    
    # Appeler l'IA
    response = call_gemini_api(full_prompt)
    return response if response else "❌ Désolé, je n'ai pas pu générer de réponse. Réessayez."


def show_chatbot():
    """Affiche l'interface du chatbot"""
    
    st.title("🤖 Assistant IA Personnel")
    st.markdown("**Posez vos questions, je suis là pour vous aider !**")
    st.markdown("---")
    
    # Initialiser la session
    init_chat_session()
    
    # Sidebar avec options
    with st.sidebar:
        st.markdown("### ⚙️ Options du Chat")
        
        include_context = st.checkbox("Utiliser le contexte", value=True, 
                                      help="L'IA connaîtra vos infos et vos cours")
        
        if st.button("🗑️ Effacer l'historique"):
            st.session_state.chat_history = []
            st.rerun()
        
        st.markdown("---")
        st.markdown("### 💡 Suggestions")
        
        suggestions = [
            "Explique-moi la régression linéaire",
            "Comment calculer une probabilité conditionnelle ?",
            "Aide-moi à déboguer mon code Python",
            "Quels sont les concepts clés en data science ?",
            "Comment réussir mes révisions ?",
            "Explique-moi le théorème de Bayes"
        ]
        
        for suggestion in suggestions:
            if st.button(f"💬 {suggestion}", key=f"suggest_{suggestion[:20]}"):
                st.session_state.chat_history.append({
                    'role': 'user',
                    'content': suggestion,
                    'timestamp': datetime.now().strftime('%H:%M')
                })
                
                # Obtenir la réponse
                response = get_ai_response(suggestion, include_context)
                st.session_state.chat_history.append({
                    'role': 'assistant',
                    'content': response,
                    'timestamp': datetime.now().strftime('%H:%M')
                })
                st.rerun()
    
    # Conteneur de chat principal
    chat_container = st.container()
    
    with chat_container:
        # Afficher l'historique
        if not st.session_state.chat_history:
            st.info("""
👋 **Bienvenue !** Je suis votre assistant IA personnel.

Je peux vous aider avec :
- 📚 **Explications de cours** (maths, stats, probabilités, code...)
- 🎯 **Résolution d'exercices** (guidage pas à pas)
- 💻 **Débogage de code** (Python, SQL, R...)
- 📝 **Méthodologie** (comment réviser, organiser son travail...)
- ❓ **Questions générales** sur la data science

**Posez-moi votre première question ci-dessous !** 👇
            """)
        else:
            # Afficher chaque message
            for msg in st.session_state.chat_history:
                if msg['role'] == 'user':
                    with st.chat_message("user", avatar="👤"):
                        st.markdown(msg['content'])
                        st.caption(msg['timestamp'])
                else:
                    with st.chat_message("assistant", avatar="🤖"):
                        st.markdown(msg['content'])
                        st.caption(msg['timestamp'])
    
    # Zone de saisie fixée en bas
    st.markdown("---")
    
    col1, col2 = st.columns([5, 1])
    
    with col1:
        user_input = st.text_input(
            "Votre message",
            placeholder="Posez votre question...",
            key="chat_input",
            label_visibility="collapsed"
        )
    
    with col2:
        send_button = st.button("📤 Envoyer", type="primary", use_container_width=True)
    
    # Traiter l'envoi
    if send_button and user_input:
        # Ajouter le message utilisateur
        st.session_state.chat_history.append({
            'role': 'user',
            'content': user_input,
            'timestamp': datetime.now().strftime('%H:%M')
        })
        
        # Obtenir la réponse de l'IA
        with st.spinner("🤔 Je réfléchis..."):
            response = get_ai_response(user_input, include_context)
        
        # Ajouter la réponse
        st.session_state.chat_history.append({
            'role': 'assistant',
            'content': response,
            'timestamp': datetime.now().strftime('%H:%M')
        })
        
        # Recharger pour afficher
        st.rerun()
    
    # Statistiques du chat (en bas)
    if st.session_state.chat_history:
        st.markdown("---")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("💬 Messages", len(st.session_state.chat_history))
        
        with col2:
            user_msgs = len([m for m in st.session_state.chat_history if m['role'] == 'user'])
            st.metric("❓ Questions posées", user_msgs)
        
        with col3:
            ai_msgs = len([m for m in st.session_state.chat_history if m['role'] == 'assistant'])
            st.metric("💡 Réponses données", ai_msgs)


def show_quick_help():
    """Affiche une aide rapide contextuelle"""
    
    st.markdown("### 💡 Aide Rapide")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        **📚 Exemples de questions :**
        - "Explique-moi la loi normale"
        - "Comment faire une régression en Python ?"
        - "Quelle est la différence entre moyenne et médiane ?"
        - "Aide-moi avec cet exercice : [copier l'énoncé]"
        """)
    
    with col2:
        st.markdown("""
        **✨ Astuces :**
        - Soyez précis dans vos questions
        - N'hésitez pas à demander des exemples
        - Vous pouvez copier-coller du code pour débogage
        - L'IA se souvient de la conversation
        """)


if __name__ == "__main__":
    show_chatbot()
