import subprocess

remote_user = "kali"
remote_host = "192.168.91.129"

remote_cmd = (
    "tar -xf - -C /dev/shm && "
    "cd /dev/shm && "
    "mkdir -p scan_outputs &&"
    "python3 final2.py && "
   
)

ssh_cmd = ["ssh", f"{remote_user}@{remote_host}", remote_cmd]

with subprocess.Popen(
    ["tar", "cf", "-", "final2.py", "final2.yaml"],
    stdout=subprocess.PIPE
) as tar_proc, subprocess.Popen(
    ssh_cmd,
    stdin=tar_proc.stdout,
    stdout=subprocess.PIPE,
    stderr=subprocess.PIPE,
    text=True
) as ssh_proc:
    tar_proc.stdout.close()
    out, err = ssh_proc.communicate()

subprocess.run(
    ["scp","-r" ,f"{remote_user}@{remote_host}:/dev/shm/scan_outputs","."],
    check=True
    )

cleanup_cmd = (
    "rm -rf /dev/shm/scan_outputs && "
    "rm -f /dev/shm/final2.py /dev/shm/final2.yaml"
)
subprocess.run(["ssh", f"{remote_user}@{remote_host}", cleanup_cmd], check=True)

print("---- OUTPUT ----")
print(out)
print(err)
