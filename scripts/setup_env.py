#!/usr/bin/env python3
"""
Setup script for AI-Driven NLP to SQL Query and Visualization project
This script helps set up the development environment
"""
import os
import sys
import subprocess
import shutil
from pathlib import Path

def print_header(message):
    """Print a formatted header"""
    print("\n" + "="*60)
    print(f"  {message}")
    print("="*60)

def print_step(step, message):
    """Print a formatted step"""
    print(f"\n[Step {step}] {message}")

def run_command(command, cwd=None, check=True):
    """Run a command and return the result"""
    try:
        result = subprocess.run(
            command, 
            shell=True, 
            cwd=cwd, 
            check=check,
            capture_output=True,
            text=True
        )
        return result.returncode == 0, result.stdout, result.stderr
    except subprocess.CalledProcessError as e:
        return False, e.stdout, e.stderr

def check_python_version():
    """Check if Python version is compatible"""
    print_step(1, "Checking Python version...")
    
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher is required!")
        print(f"Current version: {sys.version}")
        return False
    
    print(f"✅ Python version: {sys.version}")
    return True

def check_node_version():
    """Check if Node.js is installed"""
    print_step(2, "Checking Node.js version...")
    
    success, stdout, stderr = run_command("node --version", check=False)
    if not success:
        print("❌ Node.js is not installed!")
        print("Please install Node.js from: https://nodejs.org/")
        return False
    
    print(f"✅ Node.js version: {stdout.strip()}")
    return True

def create_virtual_environment():
    """Create Python virtual environment"""
    print_step(3, "Creating Python virtual environment...")
    
    venv_path = Path("backend/venv")
    if venv_path.exists():
        print("✅ Virtual environment already exists")
        return True
    
    success, stdout, stderr = run_command(
        "python -m venv backend/venv",
        cwd="."
    )
    
    if success:
        print("✅ Virtual environment created successfully")
        return True
    else:
        print(f"❌ Failed to create virtual environment: {stderr}")
        return False

def install_backend_dependencies():
    """Install backend dependencies"""
    print_step(4, "Installing backend dependencies...")
    
    # Determine the activation script based on OS
    if os.name == 'nt':  # Windows
        activate_script = "backend/venv/Scripts/activate"
        pip_command = "backend/venv/Scripts/pip"
    else:  # Unix/Linux/macOS
        activate_script = "backend/venv/bin/activate"
        pip_command = "backend/venv/bin/pip"
    
    # Install requirements
    success, stdout, stderr = run_command(
        f"{pip_command} install -r backend/requirements.txt",
        cwd="."
    )
    
    if success:
        print("✅ Backend dependencies installed successfully")
        return True
    else:
        print(f"❌ Failed to install backend dependencies: {stderr}")
        return False

def install_frontend_dependencies():
    """Install frontend dependencies"""
    print_step(5, "Installing frontend dependencies...")
    
    success, stdout, stderr = run_command(
        "npm install",
        cwd="frontend"
    )
    
    if success:
        print("✅ Frontend dependencies installed successfully")
        return True
    else:
        print(f"❌ Failed to install frontend dependencies: {stderr}")
        return False

def create_env_file():
    """Create .env file from template"""
    print_step(6, "Creating environment file...")
    
    env_file = Path(".env")
    env_example = Path(".env.example")
    
    if env_file.exists():
        print("✅ .env file already exists")
        return True
    
    if env_example.exists():
        shutil.copy(env_example, env_file)
        print("✅ .env file created from template")
        print("⚠️  Please edit .env file and add your configuration values")
        return True
    else:
        print("❌ .env.example file not found")
        return False

def print_next_steps():
    """Print next steps for the user"""
    print_header("Setup Complete! Next Steps:")
    
    print("\n1. Configure your environment:")
    print("   - Edit .env file with your MySQL and Gemini API credentials")
    print("   - Update database connection settings")
    
    print("\n2. Start the backend server:")
    if os.name == 'nt':  # Windows
        print("   - backend\\venv\\Scripts\\activate")
    else:  # Unix/Linux/macOS
        print("   - source backend/venv/bin/activate")
    print("   - cd backend")
    print("   - python app_new.py")
    
    print("\n3. Start the frontend development server (in a new terminal):")
    print("   - cd frontend")
    print("   - npm start")
    
    print("\n4. Access the application:")
    print("   - Frontend: http://localhost:3000")
    print("   - Backend API: http://localhost:5000")
    
    print("\n5. Test database connection:")
    print("   - python scripts/test_connections.py")

def main():
    """Main setup function"""
    print_header("AI-Driven NLP to SQL Query Setup")
    
    # Check prerequisites
    if not check_python_version():
        sys.exit(1)
    
    if not check_node_version():
        sys.exit(1)
    
    # Setup backend
    if not create_virtual_environment():
        sys.exit(1)
    
    if not install_backend_dependencies():
        sys.exit(1)
    
    # Setup frontend
    if not install_frontend_dependencies():
        sys.exit(1)
    
    # Create configuration
    create_env_file()
    
    # Print next steps
    print_next_steps()
    
    print("\n✅ Setup completed successfully!")

if __name__ == "__main__":
    main()
