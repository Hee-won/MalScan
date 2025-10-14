import sys
import Levenshtein
# pip install python-Levenshtein
import json


def load_package_names():
    with open('./data/top_1000_packages_npm.json', 'r') as f:
        return json.load(f)

def compare_names(target_package):
    top_packages = load_package_names()
    suspicious_packages = []
    for pkg in top_packages:
        distance = Levenshtein.distance(target_package, pkg)
        if 0 < distance <= 2:
            suspicious_packages.append({'package': pkg, 'distance': distance})
    return suspicious_packages

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python name_comparison.py <PKG_NAME>")
        sys.exit(1)
    target_package = sys.argv[1]
    results = compare_names(target_package)
    with open('report.txt', 'a') as report:
        report.write("\n[Name Comparison Results]\n")
        if results:
            report.write(f"Suspect package similar to {target_package}\n")
            for res in results:
                report.write(f"- {res['package']} (Levenshtein distance: {res['distance']})\n")
        else:
            report.write("No suspiciously similar packages were found.\n")
