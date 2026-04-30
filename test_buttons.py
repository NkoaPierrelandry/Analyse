#!/usr/bin/env python3
"""
Script de test pour vérifier le fonctionnement des boutons d'impression et PDF
"""
import time
import subprocess
import sys

def test_buttons():
    """Test les boutons d'impression et PDF"""
    print("🔍 Test des boutons d'impression et PDF...")

    # Ouvrir la page dans un navigateur
    try:
        subprocess.run([
            "python3", "-c", """
import webbrowser
webbrowser.open('http://localhost:5000/stats')
print('Page ouverte dans le navigateur')
"""
        ], check=True)
    except subprocess.CalledProcessError as e:
        print(f"❌ Erreur lors de l'ouverture du navigateur: {e}")
        return False

    print("✅ Page ouverte avec succès")
    print("📋 Instructions de test manuel:")
    print("1. Vérifiez que la page se charge correctement")
    print("2. Cliquez sur le bouton 'Imprimer' - une boîte d'impression devrait s'ouvrir")
    print("3. Cliquez sur le bouton 'Exporter PDF' - un PDF devrait être généré")
    print("4. Vérifiez la console du navigateur (F12) pour les messages de débogage")

    return True

if __name__ == "__main__":
    success = test_buttons()
    sys.exit(0 if success else 1)