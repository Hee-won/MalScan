import sys
import subprocess
import json

MALICIOUS_KEYWORDS = [
    'preinstall', 
    'postinstall', 
    'node index.js', 
    'rm ', 
    'wget ', 
    'curl ', 
    'nc ', 
    'bash ', 
    'exec ', 
    'eval ', 
    'sudo ', 
    'chmod ', 
    'chown ', 
    'scp ', 
    'sftp ', 
    'tftp ', 
    'telnet ']

def get_package_scripts(package_input):
    result = subprocess.run(['npm', 'view', package_input, 'scripts', '--json'], capture_output=True, text=True)
    if result.returncode != 0 or not result.stdout.strip():
        return None
    try:
        scripts = json.loads(result.stdout)
        return scripts
    except json.JSONDecodeError:
        return None

def analyze_scripts(scripts):
    suspicious_scripts = {}
    for script_name, command in scripts.items():
        if any(keyword in command for keyword in MALICIOUS_KEYWORDS):
            suspicious_scripts[script_name] = command
    return suspicious_scripts

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python3 scripts_check.py <PKG_NAME[@PKG_VERSION]>")
        sys.exit(1)
    package_input = sys.argv[1]
    scripts = get_package_scripts(package_input)
    with open('report.txt', 'a', encoding='utf-8') as report:
        report.write("\n[Script Inspection Results]\n")
        if scripts is None:
            report.write(f"Failed to get scripts for {package_input}.\n")
        else:
            suspicious_scripts = analyze_scripts(scripts)
            if suspicious_scripts:
                report.write("Suspicious scripts detected.\n")
                for name, cmd in suspicious_scripts.items():
                    report.write(f"- {name}: {cmd}\n")
            else:
                report.write("No suspicious scripts detected.\n")
