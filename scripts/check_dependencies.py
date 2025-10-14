import sys
import subprocess
import json

def get_dependencies(package_input):
    result = subprocess.run(['npm', 'view', package_input, 'dependencies', '--json'], capture_output=True, text=True)
    if result.returncode != 0 or not result.stdout.strip():
        return None
    try:
        dependencies = json.loads(result.stdout)
        return dependencies
    except json.JSONDecodeError:
        return None

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python3 dependencies_check.py <PKG_NAME[@PKG_VERSION]>")
        sys.exit(1)
    package_input = sys.argv[1]
    dependencies = get_dependencies(package_input)
    with open('report.txt', 'a', encoding='utf-8') as report:
        report.write("\n[Dependency Inspection Results]\n")
        if dependencies is None:
            report.write(f"Failed to get dependency list of {package_input}.\n")
        else:
            report.write(f"Dependency list of {package_input}\n")
            for dep, version in dependencies.items():
                report.write(f"- {dep}@{version}\n")
