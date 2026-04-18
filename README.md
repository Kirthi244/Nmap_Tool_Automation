
# Nmap Automation Tool

## Overview

This project automates network scanning using Nmap. It reduces manual effort and standardizes reconnaissance tasks. Users can run different types of scans, provide targets, and store results in structured formats.


## Features

* Automated Nmap scans (Quick, Full, Stealth)
* Supports single IP, multiple IPs, and domains
* Custom port scanning
* OS detection
* Service detection
* Output in TXT, XML, and JSON formats
* Batch scanning support
* Logging of scan results


## Tech Stack

* Python 3.x
* Nmap
* python-nmap library or subprocess module


## Project Structure

nmap-automation/
│── main.py
│── scanner.py
│── config.py
│── utils.py
│── output/
│── logs/
│── requirements.txt
│── README.md



## Installation

1. Clone the repository
   git clone [https://github.com/your-username/nmap-automation.git](https://github.com/your-username/nmap-automation.git)
   cd nmap-automation

2. Install dependencies
   pip install -r requirements.txt

3. Install Nmap

Linux:
sudo apt install nmap

Windows:
Download from [https://nmap.org/download.html](https://nmap.org/download.html)



## Usage

Basic Scan:
python main.py --target 192.168.1.1

Full Scan:
python main.py --target 192.168.1.1 --scan full

Custom Ports:
python main.py --target 192.168.1.1 --ports 22,80,443

Multiple Targets:
python main.py --target targets.txt



## Scan Types

Quick    - Fast scan of common ports
Full     - Scans all ports
Stealth  - SYN scan
OS       - Detect operating system
Service  - Detect running services



## Output

Results are stored in the output folder:

* scan.txt
* scan.xml
* scan.json



## Workflow

1. Enter target IP or domain
2. Choose scan type
3. Run the tool
4. Results are saved automatically



## Disclaimer

This tool is for educational and authorized use only. Unauthorized scanning is illegal.



## Author

A. Kiruthika
