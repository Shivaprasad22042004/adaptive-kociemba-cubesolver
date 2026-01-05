#!/usr/bin/env python3

"""
Demonstration script for the Kociemba CLI

This script shows various CLI capabilities with simple, solvable examples.
"""

import subprocess
import sys
import time

def run_command(cmd, description):
    """Run a CLI command and show the results."""
    print(f"\n🎯 {description}")
    print("=" * 60)
    print(f"Command: {cmd}")
    print()
    
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=30)
        print(result.stdout)
        if result.stderr:
            print("STDERR:", result.stderr)
        return result.returncode == 0
    except subprocess.TimeoutExpired:
        print("⏰ Command timed out")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def main():
    """Run CLI demonstration."""
    print("🎯 KOCIEMBA CLI DEMONSTRATION")
    print("=" * 80)
    
    # Test cases that should work quickly
    test_cases = [
        ("python kociemba_cli.py --help", "Show help information"),
        ("python kociemba_cli.py solve \"R\"", "Solve simple 1-move scramble"),
        ("python kociemba_cli.py solve \"R U\" --verbose", "Solve 2-move scramble with details"),
        ("python kociemba_cli.py solve \"R\" --json", "JSON output format"),
        ("python kociemba_cli.py validate \"R U R'\"", "Validate cube state"),
        ("python kociemba_cli.py validate \"\" --json", "Validate solved cube (JSON)"),
        ("python kociemba_cli.py benchmark --count 2 --length 3", "Small benchmark test"),
    ]
    
    passed = 0
    total = len(test_cases)
    
    for cmd, description in test_cases:
        success = run_command(cmd, description)
        if success:
            passed += 1
            print("✅ SUCCESS")
        else:
            print("❌ FAILED")
        
        time.sleep(1)  # Brief pause between tests
    
    print(f"\n📊 DEMONSTRATION SUMMARY")
    print("=" * 80)
    print(f"Tests passed: {passed}/{total} ({passed/total*100:.1f}%)")
    
    if passed == total:
        print("🎉 All CLI features working correctly!")
    else:
        print("⚠️ Some CLI features may need attention")
    
    print(f"\n💡 Try interactive mode:")
    print("   python kociemba_cli.py interactive")
    print(f"\n📖 For more help:")
    print("   python kociemba_cli.py --help")
    print("   python kociemba_cli.py solve --help")

if __name__ == "__main__":
    main()