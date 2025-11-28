#!/usr/bin/env python3
"""
Run tests for all tools in the cli-tools repository using pytest.

Requires development dependencies to be installed:
    python scripts/install-all.py --dev
"""
import os
import subprocess
import sys
from pathlib import Path

def run_tests_for_tool(tool_path):
    """Run tests for a single tool using pytest."""
    tests_dir = tool_path / "tests"
    if not tests_dir.exists():
        print(f"⚠ No tests directory found for {tool_path.name}")
        return True  # Not an error if no tests exist
    
    print(f"Running tests for {tool_path.name}...")
    
    try:
        subprocess.run([
            sys.executable, "-m", "pytest", str(tests_dir), "-v"
        ], cwd=tool_path, check=True, capture_output=True, text=True)
        print(f"Tests passed for {tool_path.name}")
        return True
    except FileNotFoundError:
        print("✗ pytest not found! Install development dependencies first:")
        print("   python scripts/install-all.py --dev")
        return False
    except subprocess.CalledProcessError as e:
        print(f"✗ Tests failed for {tool_path.name}")
        if e.stdout:
            print("STDOUT:", e.stdout)
        if e.stderr:
            print("STDERR:", e.stderr)
        return False

def main():
    """Run tests for all tools found in the tools directory."""
    repo_root = Path(__file__).parent.parent
    tools_dir = repo_root / "tools"
    
    if not tools_dir.exists():
        print("No tools directory found!")
        return 1
    
    tool_dirs = [d for d in tools_dir.iterdir() if d.is_dir() and (d / "pyproject.toml").exists()]
    
    if not tool_dirs:
        print("No tools found to test!")
        return 1
    
    print(f"Found {len(tool_dirs)} tools to test:")
    for tool_dir in tool_dirs:
        print(f"  - {tool_dir.name}")
    print()
    
    success_count = 0
    for tool_dir in tool_dirs:
        if run_tests_for_tool(tool_dir):
            success_count += 1
    
    print(f"\nTesting complete: {success_count}/{len(tool_dirs)} tools passed")
    
    if success_count == len(tool_dirs):
        print("All tests passed!")
        return 0
    else:
        print("Some tests failed. Check the output above for details.")
        return 1

if __name__ == "__main__":
    sys.exit(main())