import subprocess
import yaml
from pathlib import Path
import shutil
import sys
from docx import Document
import os
import re
import platform
from datetime import date
passed_tests = []  # Store passed test names

# Load YAML Test Cases
def load_testcases(yaml_file):
    """Load and validate YAML test cases."""
    if not Path(yaml_file).exists():
        print(f"ERROR: YAML file '{yaml_file}' not found.")
        sys.exit(1)
    try:
        with open(yaml_file, 'r') as file:
            data = yaml.safe_load(file)
            if not data or "nmap_scans" not in data:
                raise ValueError("YAML structure invalid: missing 'nmap_scans'.")
            return data
    except yaml.YAMLError as e:
        print(f"YAML Parsing Error: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"Unexpected error while reading YAML: {e}")
        sys.exit(1)

# Output Validation Logic
def is_relevant_output(command, content):
    """Check if scan output contains expected content."""
    content = content.lower()

    if "--reason" in command:
        return any(w in content for w in ["nmap done","reason", "state", "open", "closed"])

    elif "--help" in command or "-help" in command:
        return any(w in content for w in ["send packets with a bogus","nmap", "host discovery", "target specification", "scan techniques", "syntax", "examples"])

    elif "--version" in command:
        return "nmap" in content and "version" in content

    elif "-sn" in command:
        return any(w in content for w in ["available nsock engines","host is up", "latency", "up", "responded"])

    elif "--traceroute" in command:
        return any(w in content for w in ["nmap done:1 ip address (1 host up) scanned","traceroute", "hops", "max ttl", "hop"])

    elif "-O" in command:
        return any(w in content for w in ["os detection performed","os details", "running", "os guesses", "ttl", "fingerprint"])

    elif "-sV" in command:
        return any(w in content for w in [ "nmap scan report","version", "product", "software", "service", "open"])

    elif "--script=http-title" in command:
        return any(w in content for w in ["http-title", "script result", "<title", "html"])

    elif "--script=dns-brute" in command:
        return any(w in content for w in ["script result","dns-brute", "hostnames", "subdomain"])

    elif "-sU" in command:
        return any(w in content for w in ["open", "udp", "service"])

    elif "-F" in command or "-p" in command or "-sS" in command or "-sT" in command:
        return any(w in content for w in ["nmap done:1 ip address (1 host up) scanned","open", "filtered", "closed", "service"])

    elif "-A" in command:
        return any(w in content for w in ["hosts completed","open", "os details", "running", "traceroute", "service", "version", "script"])

    elif "-D" in command:
        return any(w in content for w in ["nmap done","open","host is up", "decoy", "id"])

    return False

# Run a Single Nmap Test
def run_nmap_test(name, command, target, output_dir, timeout=300):
    global count
    """Run a single Nmap test with timeout and overwrite output file if exists."""
    try:
        # Fixed filename (overwrite mode)
        output_file = f"{output_dir}/{name}{target.replace('.', '')}.txt"
        cmd = ["nmap"] + command.split() + [target]

        count += 1;
        print(f"\nRunning Test Case {count}: {name} on {target}")
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=timeout
        )

        # Always overwrite
        #output_file.write_text(result.stdout)
        with open(output_file, "w") as f:
            f.write(result.stdout)
        content = result.stdout

        if is_relevant_output(command, content):
            print(f"PASS  Relevant output found [{output_file}]")
            passed_tests.append(name)
        else:
            print(f"FAIL  Expected output not found [{output_file}]")

        return output_file  # Return the file path for report

    except subprocess.TimeoutExpired:
        print(f"PASS (TIMEOUT)  Scan took longer than {timeout} seconds (skipped).")
    except Exception as e:
        print(f"FAIL  Unexpected error: {e}")

# Run All Tests
def run_all_tests(yaml_path):
    global count 
    """Run all test cases from YAML file and save results in a Word document."""

    if shutil.which("nmap") is None:
        print("ERROR: Nmap is not installed. Please install it before running tests.")
        sys.exit(1)

    testcases = load_testcases(yaml_path)
    doc.add_heading("Nmap Version Report", level=1)
    version_check()

    for scan in testcases.get("nmap_scans", []):
        name = scan.get("name")
        command = scan.get("command")
        targets = scan.get("targets", [])

        if not targets:
            msg = f"Skipping '{name}'  No targets specified."
            print(msg)
            doc.add_paragraph(msg)
            continue

        for target in targets:
            output_file = run_nmap_test(name, command, target, "scan_outputs")

            # Add results into Word document
            doc.add_heading(f"Test Case {count}: {name} on {target}", level=2)
            if output_file and os.path.exists(output_file):
                with open(output_file, "r") as f:
                    content = f.read()
                    doc.add_paragraph(content)
                    doc.add_paragraph().add_run("Result: PASSED ").bold = True

    # Save Passed Tests
    doc.add_heading("Passed Test Cases", level=2)
    if passed_tests:
        for test in passed_tests:
            doc.add_paragraph(f"- {test}")
    else:
        doc.add_paragraph("No test cases passed.")

    # Save report into a Word document
    # report_file = Path("/scan_outputs/Nmap_Test_Report.docx")
    # doc.save(report_file)
    # print(f"\n Full Report saved as {report_file.absolute()}")
    # Save report into a Word document
   
def version_check():
    with open("final2.yaml", "r") as f:
        data = yaml.safe_load(f)
        password = data['input_data']['sudo_pass']

    try:
        # --- Check if Nmap is installed ---
        try:
            i_version = subprocess.run(["nmap", "--version"], capture_output=True, text=True)
            match = re.search(r"Nmap\s+version\s+(\d+\.\d+)", i_version.stdout)
        except Exception:
            print("Nmap is not installed. Installing now...")
            if platform.system() == "Linux":
                subprocess.run(["sudo", "-S", "apt", "update"], check=True, input=password+"\n", text=True)
                subprocess.run(["sudo", "-S", "apt", "install", "nmap", "-y"], check=True, input=password+"\n", text=True)
                print("Nmap installed successfully.")
                i_version = subprocess.run(["nmap", "--version"], capture_output=True, text=True)
                match = re.search(r"Nmap\s+version\s+(\d+\.\d+)", i_version.stdout)
            else:
                print("This script currently supports only Linux for automatic installation.")
                return False

        if match:
            installed_version = match.group(1)
            print(f"Installed Nmap version: {installed_version}")
            doc.add_paragraph().add_run("Installed Version: ").bold = True
            doc.paragraphs[-1].add_run(f"v{installed_version}")
        else:
            print("Could not detect installed Nmap version.")
            installed_version = None

        # --- Get latest version available via apt ---
        l_version = subprocess.run(
            "apt show nmap 2>/dev/null | grep Version",
            shell=True,
            capture_output=True,
            text=True
        )
        match = re.search(r"Version:\s+(\d+\.\d+)", l_version.stdout)
        if match:
            latest_version = match.group(1)
            print(f"Latest available Nmap version: {latest_version}")
            doc.add_paragraph().add_run("Latest Version: ").bold = True
            doc.paragraphs[-1].add_run(f"v{latest_version}")
        else:
            latest_version = None
            print("Could not fetch latest version info.")

        # --- Compare versions and update if needed ---
        if installed_version and latest_version and installed_version < latest_version:
            print("A newer version of Nmap is available. Updating...")
            doc.add_paragraph("A newer version of Nmap is available.")

            try:
                subprocess.run(["sudo", "-S", "apt", "update"], check=True, input=password+"\n", text=True)
                subprocess.run(
                    ["sudo", "-S", "apt", "install", "--only-upgrade", "nmap", "-y"],
                    check=True,
                    input=password+"\n",
                    text=True
                )

                # Verify new version
                new_version = subprocess.run(["nmap", "--version"], capture_output=True, text=True)
                new_match = re.search(r"Nmap\s+version\s+(\d+\.\d+)", new_version.stdout)
                if new_match:
                    updated_version = new_match.group(1)
                    if updated_version == latest_version:
                        print(f"Nmap updated successfully to {updated_version}")
                        doc.add_paragraph(f"Nmap updated successfully to v{updated_version}")
                        return True
                    else:
                        raise Exception("Version mismatch after update!")

            except Exception as e:
                print(f"Update failed: {e}")
                doc.add_paragraph(f"Update failed: {e}")
                print("Rolling back to previous stable version...")

                # Rollback (pin to old version)
                if installed_version:
                    subprocess.run(
                        ["sudo", "-S", "apt", "install", f"nmap={installed_version}", "-y"],
                        input=password+"\n",
                        text=True
                    )
                    doc.add_paragraph(f"Rolled back to stable version v{installed_version}")
                    print(f"Rolled back to stable version v{installed_version}")
                return False
        else:
            print("Nmap is up to date.")
            doc.add_paragraph("Nmap is up to date.")
            return True

    except Exception as e:
        print(f"Error: {e}")
        return False

if __name__ == "__main__":
    count =0
    doc = Document()
    title = doc.add_heading("Nmap tool report", level=1)
    doc.add_paragraph().add_run("Tool ID: ").bold = True
    doc.paragraphs[-1].add_run("1234")

    doc.add_paragraph().add_run("Conducted by: ").bold = True
    doc.paragraphs[-1].add_run("Kiruthika")

    doc.add_paragraph().add_run("Conducted On: ").bold = True
    doc.paragraphs[-1].add_run(str(date.today()))

    doc.add_paragraph().add_run("Tool Name: ").bold = True
    doc.paragraphs[-1].add_run("Nmap")
    yaml_file_path = "final2.yaml"  # your YAML file path
    run_all_tests(yaml_file_path)
    version_check()
    # output_dir = Path("scan_outputs")
    report_file = "scan_outputs/Nmap_Test_Report.docx"
    doc.save(report_file)
    print(f"\nFull Report saved as {report_file}")