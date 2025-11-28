#!/usr/bin/env python3
"""
Build all tools in the cli-tools repository.
"""
import os
import subprocess
import sys
from pathlib import Path

def build_tool(tool_path):
    """Build a single tool using pip."""
    print(f"Building {tool_path.name}...")
    try:
        # Clean any existing build artifacts
        build_dir = tool_path / "build"
        dist_dir = tool_path / "dist"
        if build_dir.exists():
            subprocess.run([sys.executable, "-c", f"import shutil; shutil.rmtree(r'{build_dir}')"], check=True)
        if dist_dir.exists():
            subprocess.run([sys.executable, "-c", f"import shutil; shutil.rmtree(r'{dist_dir}')"], check=True)
        
        # Build the package
        subprocess.run([
            sys.executable, "-m", "build"
        ], cwd=tool_path, check=True, capture_output=True, text=True)
        print(f"✓ Successfully built {tool_path.name}")
        return True
    except subprocess.CalledProcessError as e:
        print(f"✗ Failed to build {tool_path.name}")
        print(f"Error: {e.stderr}")
        return False

def main():
    """Build all tools found in the tools directory."""
    repo_root = Path(__file__).parent.parent
    tools_dir = repo_root / "tools"
    
    if not tools_dir.exists():
        print("No tools directory found!")
        return 1
    
    tool_dirs = [d for d in tools_dir.iterdir() if d.is_dir() and (d / "pyproject.toml").exists()]
    
    if not tool_dirs:
        print("No tools found to build!")
        return 1
    
    print(f"Found {len(tool_dirs)} tools to build:")
    for tool_dir in tool_dirs:
        print(f"  - {tool_dir.name}")
    print()
    
    success_count = 0
    for tool_dir in tool_dirs:
        if build_tool(tool_dir):
            success_count += 1
    
    print(f"\nBuild complete: {success_count}/{len(tool_dirs)} tools built successfully")
    
    if success_count == len(tool_dirs):
        print("All tools built successfully! 🎉")
        return 0
    else:
        print("Some tools failed to build. Check the output above for details.")
        return 1

if __name__ == "__main__":
    sys.exit(main())