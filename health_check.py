#!/usr/bin/env python3
"""
RAG Knowledge Base - Health Check Script
Vérifier que tous les composants sont installés et fonctionnels
"""

import os
import sys
import subprocess
from pathlib import Path

def check_python_version():
    """Vérifie la version de Python"""
    version = sys.version_info
    if version.major >= 3 and version.minor >= 9:
        print(f"✅ Python {version.major}.{version.minor}.{version.micro}")
        return True
    print(f"❌ Python 3.9+ required (you have {version.major}.{version.minor})")
    return False

def check_backend_dependencies():
    """Vérifie les dépendances backend"""
    requirements_file = Path("backend/requirements.txt")
    
    if not requirements_file.exists():
        print("❌ backend/requirements.txt not found")
        return False
    
    print("✅ backend/requirements.txt found")
    
    try:
        import fastapi
        print("✅ FastAPI installed")
    except:
        print("⚠️  FastAPI not installed (run: pip install -r backend/requirements.txt)")
        return False
    
    try:
        import chromadb
        print("✅ Chroma DB installed")
    except:
        print("⚠️  Chroma DB not installed")
        return False
    
    try:
        import PyPDF2
        print("✅ PyPDF2 installed")
    except:
        print("⚠️  PyPDF2 not installed")
        return False
    
    return True

def check_frontend_dependencies():
    """Vérifie les dépendances frontend"""
    package_file = Path("frontend/package.json")
    
    if not package_file.exists():
        print("❌ frontend/package.json not found")
        return False
    
    print("✅ frontend/package.json found")
    
    node_modules = Path("frontend/node_modules")
    if node_modules.exists():
        print("✅ node_modules directory found")
        return True
    else:
        print("⚠️  node_modules not found (run: cd frontend && npm install)")
        return False

def check_project_structure():
    """Vérifie la structure du projet"""
    required_dirs = [
        "backend/app",
        "frontend/src",
        "frontend/src/components",
        "frontend/src/services",
        "frontend/src/stores",
        "documents"
    ]
    
    for dir_path in required_dirs:
        if Path(dir_path).exists():
            print(f"✅ {dir_path}/")
        else:
            print(f"❌ {dir_path}/ not found")
            return False
    
    return True

def check_files():
    """Vérifie les fichiers importants"""
    required_files = [
        "README.md",
        "INSTALLATION.md",
        "QUICKSTART.md",
        "backend/app/main.py",
        "backend/app/rag_engine.py",
        "backend/app/document_processor.py",
        "frontend/src/App.vue",
        "frontend/src/components/DocumentPanel.vue",
        "frontend/src/components/QueryPanel.vue"
    ]
    
    all_found = True
    for file_path in required_files:
        if Path(file_path).exists():
            print(f"✅ {file_path}")
        else:
            print(f"❌ {file_path} not found")
            all_found = False
    
    return all_found

def check_node_version():
    """Vérifie la version de Node.js"""
    try:
        result = subprocess.run(["node", "--version"], capture_output=True, text=True)
        version = result.stdout.strip()
        print(f"✅ Node.js {version}")
        return True
    except:
        print("❌ Node.js not found")
        return False

def check_ports():
    """Vérifie si les ports sont disponibles"""
    import socket
    
    ports = {
        8000: "Backend API",
        5173: "Frontend"
    }
    
    for port, service in ports.items():
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        result = sock.connect_ex(('127.0.0.1', port))
        sock.close()
        
        if result == 0:
            print(f"⚠️  Port {port} ({service}) already in use")
        else:
            print(f"✅ Port {port} ({service}) available")

def main():
    """Exécute tous les contrôles"""
    print("=" * 60)
    print("RAG Knowledge Base - Health Check")
    print("=" * 60)
    
    checks = [
        ("Python Version", check_python_version),
        ("Project Structure", check_project_structure),
        ("Required Files", check_files),
        ("Node.js", check_node_version),
        ("Backend Dependencies", check_backend_dependencies),
        ("Frontend Dependencies", check_frontend_dependencies),
        ("Available Ports", check_ports),
    ]
    
    results = []
    for check_name, check_func in checks:
        print(f"\n📋 {check_name}:")
        try:
            result = check_func()
            results.append((check_name, result))
        except Exception as e:
            print(f"❌ Error: {e}")
            results.append((check_name, False))
    
    print("\n" + "=" * 60)
    print("SUMMARY")
    print("=" * 60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for check_name, result in results:
        status = "✅" if result else "❌"
        print(f"{status} {check_name}")
    
    print(f"\nPassed: {passed}/{total}")
    
    if passed == total:
        print("\n🎉 All checks passed! Ready to start!")
        print("\nTo start the application:")
        print("  macOS/Linux: ./start.sh")
        print("  Windows: start.bat")
        return 0
    else:
        print("\n⚠️  Some checks failed. See above for details.")
        return 1

if __name__ == "__main__":
    sys.exit(main())
