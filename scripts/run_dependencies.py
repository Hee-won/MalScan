import json
import subprocess
import os
import sys

def resolve_latest_version(package_name, version_range):
    """
    npm view <pkg> versions --json 명령으로 전체 버전 목록을 가져와
    ^, ~ 등의 범위 지정자에 맞는 최신 버전을 반환
    """
    try:
        result = subprocess.run(
            ['npm', 'view', package_name, 'versions', '--json'],
            capture_output=True, text=True, check=True
        )
        versions = json.loads(result.stdout)
        if not versions:
            return version_range  # fallback
    except subprocess.CalledProcessError:
        return version_range

    try:
        resolved = subprocess.run(
            ['npm', 'view', f'{package_name}@{version_range}', 'version', '--json'],
            capture_output=True, text=True, check=True
        )
        version = json.loads(resolved.stdout)
        return version
    except subprocess.CalledProcessError:
        return version_range

def run_main_for_dependency(package_name, version):
    resolved_name = f"{package_name}@{version}"
    subprocess.run(['python3', 'main.py', package_name, version])
    
    if os.path.exists('report.txt'):
        new_name = f"report_dependencies_{resolved_name}.txt"
        os.rename('report.txt', new_name)
        print(f"[OK] Saved {new_name}")
    else:
        print(f"[WARN] report.txt not found for {resolved_name}")

def main():
    if len(sys.argv) != 2:
        print("Usage: python3 run_dependencies.py <path/to/package.json>")
        sys.exit(1)

    package_json_path = sys.argv[1]
    if not os.path.exists(package_json_path):
        print(f"Error: {package_json_path} not found.")
        sys.exit(1)
        
    with open(package_json_path, 'r') as f:
        try:
            data = json.load(f)
        except json.JSONDecodeError:
            print("Error: Invalid JSON format in package.json")
            sys.exit(1)

    dependencies = data.get('dependencies', {})
    if not dependencies:
        print("No dependencies found in package.json.")
        sys.exit(0)

    print(f"Found {len(dependencies)} dependencies.")
    for pkg_name, version_range in dependencies.items():
        print(f"\n[INFO] Resolving {pkg_name}@{version_range}")
        resolved_version = resolve_latest_version(pkg_name, version_range)
        print(f"Resolved to {pkg_name}@{resolved_version}")
        run_main_for_dependency(pkg_name, resolved_version)

if __name__ == "__main__":
    main()