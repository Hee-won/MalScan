# maintainers_check.py

import sys
import subprocess
import json

def get_package_info(package_input):
    result = subprocess.run(['npm', 'view', package_input, '--json'], capture_output=True, text=True)
    if result.returncode != 0:
        return None
    try:
        info = json.loads(result.stdout)
        return info
    except json.JSONDecodeError:
        return None

def compare_maintainers(info):
    maintainers = set([person['name'] for person in info.get('maintainers', []) if 'name' in person])
    authors = set()
    contributors = set()
    
    author = info.get('author', {})
    if isinstance(author, dict):
        authors.add(author.get('name', ''))
    elif isinstance(author, str):
        authors.add(author)
    
    for contributor in info.get('contributors', []):
        if isinstance(contributor, dict):
            contributors.add(contributor.get('name', ''))
        elif isinstance(contributor, str):
            contributors.add(contributor)
    
    total_authors = authors.union(contributors)
    difference = maintainers.symmetric_difference(total_authors)
    return difference

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python3 maintainers_check.py <PKG_NAME[@PKG_VERSION]>")
        sys.exit(1)
    package_input = sys.argv[1]
    info = get_package_info(package_input)
    with open('report.txt', 'a', encoding='utf-8') as report:
        report.write("\n[Maintainer Inspection Results]\n")
        if info is None:
            report.write(f"Failed to get maintainers information for {package_input}.\n")
        else:
            difference = compare_maintainers(info)
            if difference:
                report.write("There is significant discrepancies between Maintainer and Author/Contributor.\n")
                for name in difference:
                    report.write(f"- {name}\n")
            else:
                report.write("No significant discrepancies between Maintainer and Author/Contributor.\n")
