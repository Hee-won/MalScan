# version_time_check.py

import sys
import subprocess
import json
from datetime import datetime

def get_package_times(package_name):
    result = subprocess.run(['npm', 'view', package_name, 'time', '--json'], capture_output=True, text=True)
    if result.returncode != 0:
        return None
    times = json.loads(result.stdout)
    return times

def analyze_time_differences(times):
    time_stamps = {k: datetime.strptime(v, '%Y-%m-%dT%H:%M:%S.%fZ') for k, v in times.items() if k not in ('created', 'modified')}
    versions = list(time_stamps.keys())
    versions.sort(key=lambda s: [int(part) if part.isdigit() else 0 for part in s.split('.')])
    suspicious_versions = []
    for i in range(1, len(versions)):
        prev_version_parts = [int(part) if part.isdigit() else 0 for part in versions[i-1].split('.')]
        curr_version_parts = [int(part) if part.isdigit() else 0 for part in versions[i].split('.')]
        for curr, prev in zip(curr_version_parts, prev_version_parts):
            if curr - prev >= 10:
                suspicious_versions.append(versions[i])
                break
    return suspicious_versions

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python3 version_time_check.py <PKG_NAME>")
        sys.exit(1)
    package_name = sys.argv[1]
    times = get_package_times(package_name)
    with open('report.txt', 'a') as report:
        report.write("\n[Version and Upload Time Inspection Results]\n")
        if times is None:
            report.write(f"Failed to get time data for {package_name}.\n")
        else:
            suspicious_versions = analyze_time_differences(times)
            if suspicious_versions:
                report.write("Suspicious version jump detected.\n")
                for version in suspicious_versions:
                    report.write(f"- {version}\n")
            else:
                report.write("No suspicious version jumps detected.\n")
