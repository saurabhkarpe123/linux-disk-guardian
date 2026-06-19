def main():
    print("Linux System Health Monitor")

if __name__ == "__main__":
    main()

import subprocess 

result = subprocess.run(
        ["hostname"],
        capture_output=True,
        text=True
)

print(result)
print(result.stdout)
print(result.returncode)
