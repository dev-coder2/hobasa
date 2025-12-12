"""
Setup script for the Semantic Topic Mapping System.
"""
import subprocess
import sys
from pathlib import Path


def main():
    print("=" * 70)
    print("Semantic Topic Mapping System - Setup")
    print("=" * 70)
    print()
    
    # Check Python version
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher is required")
        return
    
    print(f"✓ Python {sys.version_info.major}.{sys.version_info.minor} detected")
    print()
    
    # Install dependencies
    print("Installing dependencies...")
    print()
    
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print()
        print("✓ All dependencies installed successfully")
    except subprocess.CalledProcessError as e:
        print(f"❌ Error installing dependencies: {e}")
        return
    
    print()
    print("=" * 70)
    print("Setup Complete!")
    print("=" * 70)
    print()
    print("Next steps:")
    print("1. Edit .env file and add your GEMINI_API_KEY")
    print("2. Place your documents in the data/ folder")
    print("3. Run: python main.py")
    print()


if __name__ == "__main__":
    main()
