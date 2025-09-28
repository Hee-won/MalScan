# MalScan
`MalScan`is a CLI tool designed to identify malicious npm and PyPI packages, representing a practical example of a tool for verifying the validity of open-source software. Such tools employ techniques to verify whether open-source software dependencies and related components are included and used as intended by the developer.

## Prerequisite
- npm version >= 10.8.3 
- python version >= 3.10.12 


## Detectable malicious behaviors
- Typo-squatting 
- Dependency confusion attack 



## How to Use
#### [Mode 1] Generate a report for a specific package:
Generate a report based on a package name and version

```
$ git clone https://github.com/Hee-won/MalScan.git
$ cd MalScan
$ python3 main.py <PKG_NAME> [PKG_VERSION]
```
#### [Mode 2] Check registry configuration of the current environment:
```
$ python3 check_registry
```

