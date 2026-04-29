#!/usr/bin/env python3
"""
Script de verification pour deploiement sur PythonAnywhere
Verifie la structure du projet, les fichiers requis et la configuration Git
"""

import os
import json
import sys
import subprocess
from pathlib import Path

class PythonAnywhereChecker:
    def __init__(self, project_path="."):
        self.project_path = Path(project_path)
        self.errors = []
        self.warnings = []
        self.success = []
        
    def print_header(self, title):
        print("\n" + "="*60)
        print(f" {title}")
        print("="*60)
    
    def check_git_configuration(self):
        """Verifie la configuration Git"""
        self.print_header("Verification Git")
        
        try:
            # Verifie si c'est un depot git
            result = subprocess.run(["git", "rev-parse", "--git-dir"], 
                                  capture_output=True, text=True, cwd=self.project_path)
            if result.returncode == 0:
                self.success.append("✅ Depot Git initialise")
            else:
                self.errors.append("❌ Pas un depot Git")
                return
            
            # Verifie le remote origin
            result = subprocess.run(["git", "remote", "-v"], 
                                  capture_output=True, text=True, cwd=self.project_path)
            if "origin" in result.stdout:
                self.success.append("✅ Remote 'origin' configure")
                # Extrait l'URL
                for line in result.stdout.split('\n'):
                    if 'origin' in line and '(push)' in line:
                        url = line.split()[1]
                        self.success.append(f"   URL: {url}")
                        if "github.com" in url:
                            self.success.append("✅ Remote pointe vers GitHub")
                        else:
                            self.warnings.append("⚠️ Le remote ne pointe pas vers GitHub")
            else:
                self.errors.append("❌ Aucun remote 'origin' configure")
            
            # Verifie les derniers commits
            result = subprocess.run(["git", "log", "--oneline", "-1"], 
                                  capture_output=True, text=True, cwd=self.project_path)
            if result.returncode == 0:
                self.success.append(f"✅ Dernier commit: {result.stdout.strip()}")
            
            # Verifie si les changements sont pousses
            result = subprocess.run(["git", "status", "--porcelain"], 
                                  capture_output=True, text=True, cwd=self.project_path)
            if result.stdout.strip():
                self.warnings.append("⚠️ Des fichiers non committes ou non pousses")
            else:
                self.success.append("✅ Aucun fichier en attente")
                
        except Exception as e:
            self.errors.append(f"❌ Erreur Git: {str(e)}")
    
    def check_project_structure(self):
        """Verifie la structure du projet"""
        self.print_header("Structure du projet")
        
        # Fichiers requis
        required_files = ['app.py', 'requirements.txt']
        for file in required_files:
            if (self.project_path / file).exists():
                self.success.append(f"✅ {file} present")
            else:
                self.errors.append(f"❌ {file} manquant")
        
        # Dossiers optionnels
        optional_dirs = ['data', 'database', 'frontend', 'templates', 'static']
        for dir_name in optional_dirs:
            if (self.project_path / dir_name).exists():
                self.success.append(f"✅ Dossier {dir_name}/ present")
        
        # Verifie app.py contient Flask
        app_file = self.project_path / 'app.py'
        if app_file.exists():
            with open(app_file, 'r') as f:
                content = f.read()
                if 'Flask' in content and 'app = Flask' in content:
                    self.success.append("✅ app.py configure avec Flask")
                else:
                    self.warnings.append("⚠️ app.py ne semble pas etre une application Flask")
    
    def check_pythonanywhere_requirements(self):
        """Verifie les pre-requis PythonAnywhere"""
        self.print_header("Pre-requis PythonAnywhere")
        
        # Verifie requirements.txt
        req_file = self.project_path / 'requirements.txt'
        if req_file.exists():
            with open(req_file, 'r') as f:
                content = f.read()
                if 'flask' in content.lower():
                    self.success.append("✅ Flask dans requirements.txt")
                else:
                    self.warnings.append("⚠️ Flask non trouve dans requirements.txt")
        
        # Verifie l'encodage
        app_file = self.project_path / 'app.py'
        if app_file.exists():
            with open(app_file, 'r') as f:
                try:
                    content = f.read()
                    self.success.append("✅ app.py encodage UTF-8 valide")
                except:
                    self.errors.append("❌ Problemes d'encodage dans app.py")
    
    def check_data_files(self):
        """Verifie les fichiers de donnees"""
        self.print_header("Fichiers de donnees")
        
        # Verifie signes.json
        signes_file = self.project_path / 'data' / 'signes.json'
        if signes_file.exists():
            try:
                with open(signes_file, 'r') as f:
                    data = json.load(f)
                    if isinstance(data, list):
                        self.success.append(f"✅ signes.json valide: {len(data)} entites")
                    else:
                        self.errors.append("❌ signes.json doit contenir un tableau")
            except json.JSONDecodeError:
                self.errors.append("❌ signes.json JSON invalide")
            except Exception as e:
                self.errors.append(f"❌ Erreur lecture signes.json: {str(e)}")
        else:
            self.warnings.append("⚠️ data/signes.json manquant (optionnel)")
        
        # Verifie base de donnees
        db_file = self.project_path / 'database' / 'prescriptions.db'
        if db_file.exists():
            self.success.append("✅ Base de donnees SQLite presente")
        else:
            self.warnings.append("⚠️ Base de donnees SQLite manquante (sera creee a l'installation)")
    
    def check_frontend(self):
        """Verifie le frontend"""
        self.print_header("Frontend")
        
        index_file = self.project_path / 'frontend' / 'index.html'
        if index_file.exists():
            with open(index_file, 'r') as f:
                content = f.read()
                if 'fetch' in content or 'XMLHttpRequest' in content:
                    self.success.append("✅ Frontend avec appels API")
                else:
                    self.warnings.append("⚠️ Frontend sans appels API")
            self.success.append("✅ frontend/index.html present")
        else:
            self.warnings.append("⚠️ Pas de frontend (optionnel)")
    
    def generate_deployment_advice(self):
        """Genere des conseils pour le deploiement"""
        self.print_header("Conseils pour PythonAnywhere")
        
        advice = [
            "1. Creez un compte sur https://www.pythonanywhere.com",
            "",
            "2. Uploadez vos fichiers via l'onglet 'Files'",
            "   ou utilisez Git:",
            "   git clone https://github.com/NkoaPierrelandry/Analyse.git",
            "",
            "3. Creez une application web:",
            "   - Onglet 'Web' -> 'Add a new web app'",
            "   - Choisissez 'Flask'",
            "   - Chemin: /home/votre_username/Analyse/app.py",
            "",
            "4. Installez les dependances dans la console Bash:",
            "   pip install --user flask flask-cors",
            "",
            "5. Pour la base de donnees SQLite:",
            "   python3 init_db.py",
            "",
            "6. Modifiez les chemins dans app.py:",
            "   SIGNES_FILE = '/home/votre_username/Analyse/data/signes.json'",
            "   DB_PATH = '/home/votre_username/Analyse/database/prescriptions.db'",
            "",
            "7. Reload l'application dans l'onglet 'Web'",
            "",
            "8. Votre API sera disponible sur:",
            "   https://votre_username.pythonanywhere.com"
        ]
        
        for line in advice:
            print(line)
    
    def run(self):
        """Execute toutes les verifications"""
        print("\n" + "🔍 VERIFICATION POUR PYTHONANYWHERE 🔍")
        
        self.check_git_configuration()
        self.check_project_structure()
        self.check_pythonanywhere_requirements()
        self.check_data_files()
        self.check_frontend()
        
        # Resume
        self.print_header("RESUME")
        print(f"✅ Reussi: {len(self.success)}")
        for s in self.success:
            print(f"   {s}")
        
        if self.warnings:
            print(f"\n⚠️ Avertissements: {len(self.warnings)}")
            for w in self.warnings:
                print(f"   {w}")
        
        if self.errors:
            print(f"\n❌ Erreurs: {len(self.errors)}")
            for e in self.errors:
                print(f"   {e}")
            print("\n⚠️ Corrigez les erreurs avant deploiement")
        else:
            print("\n✅ ✅ ✅ Projet pret pour PythonAnywhere ! ✅ ✅ ✅")
        
        self.generate_deployment_advice()
        
        return len(self.errors) == 0

if __name__ == "__main__":
    # Chemin du projet (dossier courant ou argument)
    project_path = sys.argv[1] if len(sys.argv) > 1 else "."
    
    checker = PythonAnywhereChecker(project_path)
    success = checker.run()
    
    sys.exit(0 if success else 1)
