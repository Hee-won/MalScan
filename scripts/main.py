# main.py

import sys
import subprocess
import os

def sanitize_filename(name):
    return name.replace('@', '_').replace('/', '_')

def run_script(script_name, package_input):
    subprocess.run(['python', script_name, package_input])

if __name__ == "__main__":
    if len(sys.argv) < 2 or len(sys.argv) > 3:
        print("Usage: python3 main.py <PKG_NAME> [PKG_VERSION]")
        sys.exit(1)

    package_name = sys.argv[1]
    package_version = sys.argv[2] if len(sys.argv) == 3 else ''
    
    safe_name = sanitize_filename(package_name)
    safe_version = sanitize_filename(package_version) if package_version else 'latest'
    report_filename = "report.txt"
    changed_report_filename = f"report_{safe_name}@{safe_version}.txt"

    if package_version:
        package_input = f"{package_name}@{package_version}"
    else:
        package_input = package_name
    
    if os.path.exists(report_filename):
        os.remove(report_filename)

    with open(report_filename, 'w') as report:
        report.write(f"[Package Security Report] {package_name} {package_version}\n")
        report.write("=" * 60 + "\n\n")
    
    scripts = [
        'check_name_distance.py',      
        'check_version_time.py',   
        'check_maintainers.py',    
        'check_dependencies.py',   
        'check_scripts.py',        
        'check_index_js.py'        
    ]
    
    
    run_script('check_name_distance.py', package_name)
    run_script('check_version_time.py', package_name)
    
    
    for script in scripts:
        run_script(script, package_input)
    os.rename(report_filename, changed_report_filename)
    print("Inspection completed. Please check 'report.txt'.")
