#!/usr/bin/env python3
"""
Quick test script to verify Web Dashboard setup.

Checks:
1. All required files exist
2. Python dependencies importable
3. Data path accessible
4. JSON files readable
"""

import sys
from pathlib import Path

def test_project_structure():
    """Check if all required files exist."""
    print("🔍 Checking project structure...")
    
    required_files = [
        "backend/config.py",
        "backend/main.py",
        "backend/models/__init__.py",
        "backend/services/discussion_loader.py",
        "backend/api/discussions.py",
        "frontend/index.html",
        "frontend/css/style.css",
        "frontend/js/api.js",
        "frontend/js/ui.js",
        "frontend/js/app.js",
        "Dockerfile",
        "docker-compose.yml",
        "requirements.txt",
        "README.md",
    ]
    
    missing = []
    for file in required_files:
        if not Path(file).exists():
            missing.append(file)
    
    if missing:
        print(f"❌ Missing files: {', '.join(missing)}")
        return False
    
    print("✅ All required files exist")
    return True


def test_dependencies():
    """Check if Python dependencies are installed."""
    print("\n🔍 Checking Python dependencies...")
    
    try:
        import fastapi
        print(f"  ✅ fastapi: {fastapi.__version__}")
    except ImportError:
        print("  ❌ fastapi not installed")
        return False
    
    try:
        import pydantic
        print(f"  ✅ pydantic: {pydantic.__version__}")
    except ImportError:
        print("  ❌ pydantic not installed")
        return False
    
    try:
        import uvicorn
        print(f"  ✅ uvicorn: {uvicorn.__version__}")
    except ImportError:
        print("  ❌ uvicorn not installed")
        return False
    
    return True


def test_data_path():
    """Check if data path is accessible."""
    print("\n🔍 Checking data path...")
    
    import os
    from backend.config import DATA_PATH
    
    print(f"  DATA_PATH: {DATA_PATH}")
    
    if not DATA_PATH.exists():
        print(f"  ⚠️  Data path does not exist: {DATA_PATH}")
        print("     This is OK if you haven't run tg_analyzer yet")
        return True
    
    if not DATA_PATH.is_dir():
        print(f"  ❌ Data path is not a directory: {DATA_PATH}")
        return False
    
    # Check for chat directories
    chat_dirs = [d for d in DATA_PATH.iterdir() if d.is_dir()]
    
    if not chat_dirs:
        print("  ⚠️  No chat directories found")
        print("     Run tg_analyzer to generate discussion data")
        return True
    
    print(f"  ✅ Found {len(chat_dirs)} chat directories:")
    for chat_dir in chat_dirs:
        json_files = list(chat_dir.glob("discussions_*.json"))
        print(f"     - {chat_dir.name}: {len(json_files)} JSON files")
    
    return True


def test_discussion_loader():
    """Test DiscussionLoader can read data."""
    print("\n🔍 Testing DiscussionLoader...")
    
    try:
        from backend.services.discussion_loader import DiscussionLoader
        
        loader = DiscussionLoader()
        discussions = loader.load_all_discussions()
        
        print(f"  ✅ Loaded {len(discussions)} discussions")
        
        if discussions:
            disc = discussions[0]
            print(f"     Sample: {disc['topic'][:50]}...")
        
        return True
        
    except Exception as e:
        print(f"  ❌ Error: {e}")
        return False


def test_fastapi_app():
    """Test FastAPI app can be imported."""
    print("\n🔍 Testing FastAPI app...")
    
    try:
        from backend.main import app
        print(f"  ✅ FastAPI app imported successfully")
        print(f"     Title: {app.title}")
        print(f"     Routes: {len(app.routes)}")
        return True
    except Exception as e:
        print(f"  ❌ Error: {e}")
        return False


def main():
    print("=" * 60)
    print("TG Web Dashboard - Setup Verification")
    print("=" * 60)
    
    tests = [
        ("Project Structure", test_project_structure),
        ("Python Dependencies", test_dependencies),
        ("Data Path", test_data_path),
        ("Discussion Loader", test_discussion_loader),
        ("FastAPI App", test_fastapi_app),
    ]
    
    results = []
    for name, test_func in tests:
        try:
            result = test_func()
            results.append((name, result))
        except Exception as e:
            print(f"❌ Test '{name}' crashed: {e}")
            results.append((name, False))
    
    print("\n" + "=" * 60)
    print("Summary:")
    print("=" * 60)
    
    for name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status}: {name}")
    
    all_passed = all(result for _, result in results)
    
    if all_passed:
        print("\n🎉 All tests passed! Ready to run:")
        print("   docker-compose up --build")
    else:
        print("\n⚠️  Some tests failed. Check the output above.")
        print("   If 'Python Dependencies' failed, run:")
        print("   pip install -r requirements.txt")
    
    return 0 if all_passed else 1


if __name__ == "__main__":
    sys.exit(main())
