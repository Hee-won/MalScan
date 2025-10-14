# index_js_check.py

import sys
import requests

MALICIOUS_PATTERNS = [
    'eval(', 
    'exec(', 
    'child_process', 
    'require("child_process")', 
    'process.binding', 
    'Buffer(', 
    'http']

def check_index_js(package_input):
    url = f'https://unpkg.com/{package_input}/index.js'
    response = requests.get(url)
    if response.status_code == 200:
        content = response.text
        suspicious_lines = []
        for i, line in enumerate(content.split('\n')):
            if any(pattern in line for pattern in MALICIOUS_PATTERNS):
                suspicious_lines.append((i+1, line.strip()))
        return suspicious_lines
    else:
        return None

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python3 index_js_check.py <PKG_NAME[@PKG_VERSION]>")
        sys.exit(1)
    package_input = sys.argv[1]
    suspicious_lines = check_index_js(package_input)
    with open('report.txt', 'a', encoding='utf-8') as report:
        report.write("\n[index.js Inspection Results]\n")
        if suspicious_lines is None:
            report.write(f"Failed to get index.js of {package_input}.\n")
        elif suspicious_lines:
            report.write("Suspicious code detected in index.js\n")
            for line_no, code in suspicious_lines:
                report.write(f"Line {line_no}: {code}\n")
        else:
            report.write("No suspicious code detected in index.js.\n")
