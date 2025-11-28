#!/usr/bin/env python3
"""
Install all tools in the cli-tools repository.
"""
import os
import subprocess
import sys
from pathlib import Path

def install_tool(tool_path, dev=False):
    """Install a single tool using pip."""
    install_target = f"{tool_path}[dev]" if dev else str(tool_path)
    mode_text = "with dev dependencies" if dev else ""
    print(f"Installing {tool_path.name} {mode_text}...")
    try:
        subprocess.run([
            sys.executable, "-m", "pip", "install", "-e", install_target
        ], check=True, capture_output=True, text=True)
        print(f"[OK] Successfully installed {tool_path.name}")
        return True
    except subprocess.CalledProcessError as e:
        print(f"[ERROR] Failed to install {tool_path.name}")
        print(f"Error: {e.stderr}")
        return False

def main():
    """Install all tools found in the tools directory."""
    # Check for --dev flag
    dev_mode = "--dev" in sys.argv
    
    repo_root = Path(__file__).parent.parent
    tools_dir = repo_root / "tools"
    
    if not tools_dir.exists():
        print("No tools directory found!")
        return 1
    
    tool_dirs = [d for d in tools_dir.iterdir() if d.is_dir() and (d / "pyproject.toml").exists()]
    
    if not tool_dirs:
        print("No tools found to install!")
        return 1
    
    mode_text = " with development dependencies" if dev_mode else ""
    print(f"Found {len(tool_dirs)} tools to install{mode_text}:")
    for tool_dir in tool_dirs:
        print(f"  - {tool_dir.name}")
    print()
    
    success_count = 0
    for tool_dir in tool_dirs:
        if install_tool(tool_dir, dev=dev_mode):
            success_count += 1
    
    print(f"\nInstallation complete: {success_count}/{len(tool_dirs)} tools installed successfully")
    
    if success_count == len(tool_dirs):
        print("All tools installed successfully!")
        return 0
    else:
        print("Some tools failed to install. Check the output above for details.")
        return 1

if __name__ == "__main__":
    sys.exit(main())