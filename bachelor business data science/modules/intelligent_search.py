"""
Module de recherche intelligente dans les cours
Utilise l'IA pour recherche sémantique et filtres avancés
"""

import streamlit as st
from typing import List, Dict
from modules.database import get_courses, get_exercises
from modules.ai_generator import call_gemini_api


def search_courses_intelligent(query: str, courses: List[Dict], use_ai: bool = False) -> List[Dict]:
    """
    Recherche intelligente dans les cours
    
    Args:
        query: Requête de recherche
        courses: Liste des cours
        use_ai: Utiliser l'IA pour recherche sémantique
    
    Returns:
        Liste des cours correspondants
    """
    
    if not query:
        return courses
    
    query_lower = query.lower()
    
    # Recherche classique (mots-clés)
    classic_results = []
    for course in courses:
        # Recherche dans titre, matière, mots-clés, contenu
        searchable_text = " ".join([
            course.get('title', ''),
            course.get('subject', ''),
            course.get('keywords', ''),
            course.get('content', '')[:500]  # Limite pour performance
        ]).lower()
        
        if query_lower in searchable_text:
            classic_results.append(course)
    
    # Si IA activée, améliorer les résultats
    if use_ai and classic_results:
        try:
            # Créer un résumé des cours trouvés
            courses_summary = "\n".join([
                f"- {c.get('title', 'N/A')} ({c.get('subject', 'N/A')}): {c.get('keywords', '')}"
                for c in classic_results[:10]  # Limiter à 10 pour ne pas surcharger l'IA
            ])
            
            prompt = f"""
Tu es un assistant de recherche intelligent pour une plateforme éducative.

Requête de l'utilisateur : "{query}"

Cours disponibles :
{courses_summary}

Analyse la requête et retourne UNIQUEMENT les numéros des cours les plus pertinents (format: 1,3,5).
Si tous les cours sont pertinents, retourne "tous".
Si aucun n'est pertinent, retourne "aucun".
"""
            
            response = call_gemini_api(prompt)
            
            # Interpréter la réponse de l'IA
            if response and "aucun" not in response.lower():
                if "tous" in response.lower():
                    return classic_results
                else:
                    # Extraire les numéros
                    import re
                    numbers = [int(n) for n in re.findall(r'\d+', response)]
                    return [classic_results[i-1] for i in numbers if 0 < i <= len(classic_results)]
        
        except Exception as e:
            st.warning(f"⚠️ Recherche IA indisponible : {e}")
            return classic_results
    
    return classic_results


def show_search_interface():
    """Affiche l'interface de recherche intelligente"""
    
    st.title("🔍 Recherche Intelligente")
    st.markdown("---")
    
    # Récupérer tous les cours disponibles
    all_courses = get_courses()
    
    if not all_courses:
        st.info("📭 Aucun cours disponible pour le moment.")
        return
    
    # Barre de recherche principale
    col1, col2 = st.columns([4, 1])
    
    with col1:
        query = st.text_input(
            "🔍 Que recherchez-vous ?",
            placeholder="Ex: probabilités conditionnelles, régression linéaire, Python...",
            key="search_query"
        )
    
    with col2:
        use_ai = st.checkbox("🤖 Recherche IA", value=False, help="Utilise l'intelligence artificielle pour une recherche sémantique")
    
    st.markdown("---")
    
    # Filtres avancés
    with st.expander("⚙️ Filtres Avancés"):
        col1, col2, col3 = st.columns(3)
        
        with col1:
            # Filtre par matière
            subjects = list(set([c.get('subject', 'N/A') for c in all_courses]))
            selected_subjects = st.multiselect("📚 Matières", subjects, default=[])
        
        with col2:
            # Filtre par niveau
            levels = list(set([c.get('level', 'N/A') for c in all_courses]))
            selected_levels = st.multiselect("📊 Niveaux", levels, default=[])
        
        with col3:
            # Filtre par professeur
            professors = list(set([c.get('prof_name', 'N/A') for c in all_courses]))
            selected_profs = st.multiselect("👨‍🏫 Professeurs", professors, default=[])
    
    # Appliquer les filtres
    filtered_courses = all_courses
    
    if selected_subjects:
        filtered_courses = [c for c in filtered_courses if c.get('subject') in selected_subjects]
    
    if selected_levels:
        filtered_courses = [c for c in filtered_courses if c.get('level') in selected_levels]
    
    if selected_profs:
        filtered_courses = [c for c in filtered_courses if c.get('prof_name') in selected_profs]
    
    # Appliquer la recherche textuelle
    if query:
        filtered_courses = search_courses_intelligent(query, filtered_courses, use_ai)
    
    # Afficher les résultats
    st.markdown(f"### 📊 {len(filtered_courses)} résultat(s) trouvé(s)")
    
    if not filtered_courses:
        st.warning("Aucun cours ne correspond à vos critères de recherche.")
        st.markdown("**💡 Suggestions :**")
        st.markdown("- Essayez des mots-clés plus généraux")
        st.markdown("- Vérifiez l'orthographe")
        st.markdown("- Réduisez les filtres actifs")
        st.markdown("- Activez la recherche IA pour des résultats plus pertinents")
        return
    
    # Options de tri
    sort_option = st.selectbox(
        "Trier par",
        ["Plus récent", "Plus ancien", "Titre (A-Z)", "Matière"],
        key="sort_courses"
    )
    
    # Appliquer le tri
    if sort_option == "Plus récent":
        filtered_courses.sort(key=lambda x: x.get('created_at', ''), reverse=True)
    elif sort_option == "Plus ancien":
        filtered_courses.sort(key=lambda x: x.get('created_at', ''))
    elif sort_option == "Titre (A-Z)":
        filtered_courses.sort(key=lambda x: x.get('title', ''))
    elif sort_option == "Matière":
        filtered_courses.sort(key=lambda x: x.get('subject', ''))
    
    st.markdown("---")
    
    # Afficher les résultats
    for i, course in enumerate(filtered_courses, 1):
        with st.expander(f"📖 {i}. **{course.get('title', 'Sans titre')}** - {course.get('subject', 'N/A')}"):
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.markdown("**👨‍🏫 Professeur**")
                st.write(course.get('prof_name', 'N/A'))
            
            with col2:
                st.markdown("**📊 Niveau**")
                st.write(course.get('level', 'N/A'))
            
            with col3:
                st.markdown("**📅 Date**")
                created_at = course.get('created_at', 'N/A')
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
            
            # Aperçu du contenu
            content = course.get('content', '')
            if content:
                st.markdown("**📄 Aperçu**")
                preview = content[:300] + "..." if len(content) > 300 else content
                st.text(preview)
            
            # Actions
            col1, col2 = st.columns(2)
            
            with col1:
                if st.button(f"📥 Télécharger", key=f"download_{course['id']}"):
                    st.download_button(
                        label="Confirmer le téléchargement",
                        data=content,
                        file_name=f"{course.get('title', 'cours')}.txt",
                        mime="text/plain",
                        key=f"confirm_dl_{course['id']}"
                    )
            
            with col2:
                # Lien vers la page des exercices
                st.markdown("[🎯 Voir les exercices](#)", help="Accédez aux exercices dans 'Mes Cours'")


def show_semantic_suggestions(query: str, max_suggestions: int = 5):
    """
    Génère des suggestions de recherche basées sur l'IA
    
    Args:
        query: Requête initiale
        max_suggestions: Nombre maximum de suggestions
    """
    
    if not query or len(query) < 3:
        return
    
    try:
        prompt = f"""
Tu es un assistant de recherche pour des cours universitaires en Business Data Science.

L'étudiant a recherché : "{query}"

Suggère {max_suggestions} termes de recherche alternatifs ou connexes qui pourraient l'intéresser.
Réponds UNIQUEMENT avec une liste à puces, sans introduction.

Exemple de format :
- probabilité bayésienne
- test d'hypothèse
- distribution normale
"""
        
        response = call_gemini_api(prompt)
        
        if response:
            st.markdown("### 💡 Suggestions de recherche")
            st.markdown(response)
    
    except Exception as e:
        pass  # Silencieux si l'IA n'est pas disponible


if __name__ == "__main__":
    show_search_interface()
