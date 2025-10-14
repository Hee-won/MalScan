import sys
import os
import json
import tarfile
import tempfile
import subprocess
import Levenshtein

def load_package_names():
    with open('./data/top_1000_packages_pypi.json', 'r') as f:
        return json.load(f)

def compare_names(target_package):
    top_packages = load_package_names()
    suspicious_packages = []
    for pkg in top_packages:
        distance = Levenshtein.distance(target_package, pkg)
        if 0 < distance <= 2:
            suspicious_packages.append({'package': pkg, 'distance': distance})
    return suspicious_packages

import requests

def download_source(package_identifier):
    temp_dir = tempfile.mkdtemp(prefix="pypi_src_")

    if "==" in package_identifier:
        package_name, package_version = package_identifier.split("==")
    else:
        package_name = package_identifier
        package_version = None

    api_url = f"https://pypi.org/pypi/{package_name}/json"

    try:
        resp = requests.get(api_url, timeout=10)
        if resp.status_code != 200:
            print(f"[ERROR] Package '{package_name}' not found on PyPI.")
            return None

        data = resp.json()
        if not package_version:
            package_version = data["info"]["version"]

        releases = data.get("releases", {}).get(package_version)
        if not releases:
            print(f"[ERROR] Version {package_version} not found for {package_name}.")
            return None

        src_files = [f for f in releases if f["filename"].endswith(".tar.gz")]
        if not src_files:
            src_files = [f for f in releases if f["filename"].endswith(".zip")]

        if not src_files:
            print(f"[ERROR] No source archive (.tar.gz or .zip) found for {package_name} {package_version}.")
            return None

        src_url = src_files[0]["url"]
        src_filename = os.path.join(temp_dir, os.path.basename(src_url))

        print(f"[INFO] Downloading {src_url}")
        r = requests.get(src_url, stream=True, timeout=20)
        r.raise_for_status()
        with open(src_filename, "wb") as f:
            for chunk in r.iter_content(chunk_size=8192):
                f.write(chunk)

        print(f"[OK] Source downloaded to {src_filename}")
        return src_filename

    except requests.RequestException as e:
        print(f"[ERROR] Failed to download source: {e}")
        return None

def extract_and_scan(src_file):
    extract_dir = tempfile.mkdtemp(prefix="extract_")
    root_dir_name = None
    try:
        if src_file.endswith(".tar.gz"):
            with tarfile.open(src_file, "r:gz") as tar:
                tar.extractall(extract_dir)
                members = [m for m in tar.getmembers() if "/" in m.name]
                if members:
                    root_dir_name = members[0].name.split("/")[0]
        elif src_file.endswith(".zip"):
            subprocess.run(['unzip', '-q', src_file, '-d', extract_dir])
            for item in os.listdir(extract_dir):
                if os.path.isdir(os.path.join(extract_dir, item)):
                    root_dir_name = item
                    break

        setup_paths = []
        for root, _, files in os.walk(extract_dir):
            for f in files:
                if f in ["setup.py", "pyproject.toml", "setup.cfg"]:
                    setup_paths.append(os.path.join(root, f))

        findings = []
        suspicious_keywords = [
            "os.system", "subprocess", "eval(", "exec(", "open('/etc","rm -rf", "socket", "requests.get("]

        for setup_path in setup_paths:
            try:
                with open(setup_path, 'r', errors='ignore') as sf:
                    lines = sf.readlines()
                    for lineno, line in enumerate(lines, start=1):
                        for keyword in suspicious_keywords:
                            if keyword in line:
                                findings.append(f"{setup_path}:{lineno}: contains '{keyword}'")
            except Exception as fe:
                findings.append(f"{setup_path}: Error reading file - {fe}")
        return setup_paths, findings, extract_dir, root_dir_name
    except Exception as e:
        return [], [f"Error scanning source: {e}"], extract_dir, root_dir_name

def write_report(package_name, name_results, setup_files, findings, package_version=None, extract_dir=None, root_dir_name=None):
    report_name = f"report_{package_name}{'_' + package_version if package_version else ''}.txt"
    with open(report_name, 'w') as report:
        report.write(f"[Package Security Report] {package_name} {package_version or '(latest)'}\n")
        report.write("="*60 + "\n\n")

        report.write("[Name Comparison Results]\n")
        if name_results:
            report.write(f"Suspiciously similar packages to '{package_name}':\n")
            for res in name_results:
                report.write(f"- {res['package']} (Levenshtein distance: {res['distance']})\n")
        else:
            report.write("No suspiciously similar packages found.\n")
        report.write("\n")

        def shorten(path):
            if extract_dir and path.startswith(extract_dir):
                rel = os.path.relpath(path, extract_dir)
                return rel
            return path

        report.write("[Setup Files Found]\n")
        if setup_files:
            for path in setup_files:
                report.write(f"- {shorten(path)}\n")
        else:
            report.write("No setup.py / pyproject.toml / setup.cfg found.\n")
        report.write("\n")

        report.write("[Suspicious Code Findings]\n")
        if findings:
            for f in findings:
                # 예: "<path>:123: contains 'os.system'"
                parts = f.split(": contains ")
                if len(parts) == 2:
                    file_and_line = parts[0]
                    keyword = parts[1]
                    if ":" in file_and_line:
                        filepath, lineno = file_and_line.rsplit(":", 1)
                        report.write(f"- {shorten(filepath)} (line {lineno}): contains {keyword}\n")
                    else:
                        report.write(f"- {shorten(file_and_line)}: contains {keyword}\n")
                else:
                    report.write(f"- {f}\n")
        else:
            report.write("No suspicious keywords detected.\n")

    print(f"[OK] Security report saved: {report_name}")
    
if __name__ == "__main__":
    if len(sys.argv) < 2 or len(sys.argv) > 3:
        print("Usage: python secure_inspect_setup.py <PKG_NAME> [PKG_VERSION]")
        sys.exit(1)

    package_name = sys.argv[1]
    package_version = sys.argv[2] if len(sys.argv) == 3 else None

    print(f"[INFO] Inspecting {package_name} {package_version or '(latest)'}...")

    name_results = compare_names(package_name)

    print("[INFO] Downloading source (no install)...")
    pkg_identifier = f"{package_name}=={package_version}" if package_version else package_name
    src_path = download_source(pkg_identifier)

    if not src_path:
        print("[ERROR] Failed to download source for", pkg_identifier)
        sys.exit(1)
    setup_files, findings, extract_dir, root_dir_name = extract_and_scan(src_path)
    write_report(package_name, name_results, setup_files, findings, package_version, extract_dir, root_dir_name)