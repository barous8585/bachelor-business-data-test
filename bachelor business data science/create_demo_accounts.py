#!/usr/bin/env python3
"""
Script pour créer des comptes de démonstration
"""

import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

from modules.database import create_user, get_user_by_username

def create_demo_accounts():
    """Crée des comptes de test pour professeur et étudiant"""
    
    accounts = [
        {
            'username': 'prof_demo',
            'email': 'prof@demo.fr',
            'password': 'prof123',
            'role': 'professeur',
            'full_name': 'Professeur Démo'
        },
        {
            'username': 'etudiant_demo',
            'email': 'etudiant@demo.fr',
            'password': 'etudiant123',
            'role': 'étudiant',
            'full_name': 'Étudiant Démo'
        },
        {
            'username': 'martin',
            'email': 'martin@uco.fr',
            'password': 'martin123',
            'role': 'professeur',
            'full_name': 'Dr. Martin',
            'promo': None
        },
        {
            'username': 'sophie',
            'email': 'sophie@uco.fr',
            'password': 'sophie123',
            'role': 'étudiant',
            'full_name': 'Sophie Durand',
            'promo': 'B1 2025-2026'
        }
    ]
    
    print("🔧 Création des comptes de démonstration...\n")
    
    for account in accounts:
        username = account['username']
        
        # Vérifier si le compte existe déjà
        existing = get_user_by_username(username)
        
        if existing:
            print(f"⚠️  {username} existe déjà (ignoré)")
        else:
            try:
                user_id = create_user(
                    username=account['username'],
                    email=account['email'],
                    password=account['password'],
                    role=account['role'],
                    full_name=account['full_name'],
                    promo=account.get('promo')
                )
                
                if user_id:
                    print(f"✅ {username} créé (ID: {user_id})")
                    print(f"   → Email: {account['email']}")
                    print(f"   → Mot de passe: {account['password']}")
                    print(f"   → Rôle: {account['role']}")
                    print(f"   → Nom: {account['full_name']}\n")
                else:
                    print(f"❌ Erreur lors de la création de {username}\n")
            except Exception as e:
                print(f"❌ Erreur pour {username}: {e}\n")
    
    print("\n" + "="*60)
    print("📋 RÉCAPITULATIF DES COMPTES DÉMO")
    print("="*60)
    print("\n🧑‍🏫 COMPTES PROFESSEURS :")
    print("   • Username: prof_demo | Password: prof123")
    print("   • Username: martin    | Password: martin123")
    print("\n🎓 COMPTES ÉTUDIANTS :")
    print("   • Username: etudiant_demo | Password: etudiant123")
    print("   • Username: sophie        | Password: sophie123")
    print("\n✅ Les comptes sont prêts à être utilisés !")
    print("="*60)

if __name__ == "__main__":
    create_demo_accounts()
