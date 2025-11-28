#!/usr/bin/env python3
"""
Pre-commit validation script for cli-tools repository.

Run this before committing to ensure code quality and test coverage.
"""
import subprocess
import sys
from pathlib import Path

def run_command(cmd, description, cwd=None):
    """Run a command and report results."""
    print(f"\n🔍 {description}...")
    try:
        subprocess.run(cmd, cwd=cwd, check=True, capture_output=True, text=True)
        print(f"✅ {description} - PASSED")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} - FAILED")
        if e.stdout:
            print("STDOUT:", e.stdout)
        if e.stderr:
            print("STDERR:", e.stderr)
        return False
    except FileNotFoundError:
        print(f"⚠️  {description} - SKIPPED (tool not available)")
        return True  # Don't fail for optional tools

def main():
    """Run pre-commit checks."""
    print("🚀 Running pre-commit validation...")
    
    # Get the repository root (parent of scripts directory)
    repo_root = Path(__file__).parent.parent
    xlsx_tool_dir = repo_root / "tools" / "xlsx-to-csv"
    
    checks_passed = 0
    total_checks = 0
    
    # Check 1: Run all tests
    total_checks += 1
    if run_command([sys.executable, "scripts/test-all.py"], "Running all tests", cwd=repo_root):
        checks_passed += 1
    
    # Check 2: Code style check (if flake8 is available and tool exists)
    if xlsx_tool_dir.exists():
        total_checks += 1
        if run_command([
            sys.executable, "-m", "flake8", str(xlsx_tool_dir / "xlsx_to_csv"), 
            "--max-line-length=120", "--count", "--statistics"
        ], "Code style check", cwd=xlsx_tool_dir):
            checks_passed += 1
        
        # Check 3: Black formatting check (if black is available)
        total_checks += 1
        if run_command([
            sys.executable, "-m", "black", str(xlsx_tool_dir / "xlsx_to_csv"), "--check"
        ], "Code formatting check", cwd=xlsx_tool_dir):
            checks_passed += 1
    
    # Summary
    print("\n📊 Pre-commit validation summary:")
    print(f"   Checks passed: {checks_passed}/{total_checks}")
    
    if checks_passed == total_checks:
        print("🎉 All checks passed! Ready to commit.")
        return 0
    else:
        print("❌ Some checks failed. Please fix issues before committing.")
        return 1

if __name__ == "__main__":
    sys.exit(main())