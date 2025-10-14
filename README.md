# MalScan
`MalScan`is a CLI tool designed to identify malicious npm and PyPI packages, representing a practical example of a tool for verifying the validity of open-source software. Such tools employ techniques to verify whether open-source software dependencies and related components are included and used as intended by the developer.

## Prerequisite
- npm version >= 10.8.3 
- python version >= 3.10.12 


## Detectable malicious behaviors
- Typo-squatting attack
- Dependency confusion attack 



## How to Use
#### [Mode 1] Generate a report for a specific npm package:
Generate a report based on a package name and version

```
$ git clone https://github.com/Hee-won/MalScan.git
$ cd MalScan/scripts
$ python3 main.py <PKG_NAME> [PKG_VERSION]
```
#### [Mode 2] Check registry configuration of the current npm environment:
```
$ python3 check_registry.py
```
#### [Mode 3] Safely inspect setup.py for PyPI packages before installation:
```
$ python3 check_setup_py.py <PKG_NAME> [PKG_VERSION]
```
