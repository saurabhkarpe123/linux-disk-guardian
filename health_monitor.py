import subprocess
import os
def get_filesystem_usage():
    result = subprocess.run(["df", "-h"], capture_output=True, text=True)
    return result.stdout

def get_directory_usage():
    # Note: sudo is used here to avoid permission errors on system folders
    result = subprocess.run(
        ["du", "-h", "--max-depth=1", "/"],
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        text=True
    )
    return result.stdout

def analyze_filesystem_usage(df_output):
    print("\nFILESYSTEM HEALTH REPORT")
    print("=" * 115)
    
    # Define a consistent format: 
    # Filesystem: 20, Size: 8, Used: 8, Avail: 8, Use%: 8, Mounted On: 35, Status: 12
    fmt = "{:<20} {:<8} {:<8} {:<8} {:<8} {:<35} {:<12}"
    
    print(fmt.format("Filesystem", "Size", "Used", "Avail", "Use%", "Mounted On", "Status"))
    print("-" * 115)

    lines = df_output.splitlines()
    for line in lines[1:]:
        columns = line.split()
        if len(columns) < 6:
            continue

        fs, size, used, avail, use, mounted = columns[:6]
        
        # Calculate status
        try:
            percentage = int(use.replace("%", ""))
            if percentage >= 90: status = "🔴 CRITICAL"
            elif percentage >= 75: status = "🟡 WARNING"
            else: status = "🟢 HEALTHY"
        except ValueError:
            status = "UNKNOWN"

        print(fmt.format(fs, size, used, avail, use, mounted, status))

def analyze_directory_usage(du_output):

    print("\nDIRECTORY USAGE REPORT")
    print("=" * 65)

    fmt = "{:<50} {:>10}"

    print(fmt.format("Directory", "Size"))
    print("-" * 65)

    lines = du_output.splitlines()

    directories = []

    for line in lines:

        columns = line.split(maxsplit=1)

        if len(columns) != 2:
            continue

        size = columns[0]
        directory = columns[1]

        # Skip virtual/system directories
        if directory in ["/proc", "/sys", "/dev"]:
            continue

        directories.append((directory, size))

    # Simple size conversion for sorting
    def size_to_bytes(size):

        unit = size[-1]

        if unit == "K":
            return float(size[:-1]) * 1024
        elif unit == "M":
            return float(size[:-1]) * 1024 ** 2
        elif unit == "G":
            return float(size[:-1]) * 1024 ** 3
        elif unit == "T":
            return float(size[:-1]) * 1024 ** 4
        else:
            try:
                return float(size)
            except:
                return 0

    directories.sort(
        key=lambda x: size_to_bytes(x[1]),
        reverse=True
    )
    
    # Remove the total line for "/"
    directories = [d for d in directories if d[0] != "/"]
    
    # show only the top 10 directories
    directories = directories[:10]

    for directory, size in directories:
        print(fmt.format(directory, size))
        

def main():

    if os.geteuid() != 0:
        print("please run as root:")
        print("sudo python3 health_monitor.py")
        return
    
    print("=" * 115)
    print("Linux Disk Guardian v0.1")
    print("=" * 115)

    try:
        analyze_filesystem_usage(get_filesystem_usage())
        analyze_directory_usage(get_directory_usage())
    except Exception as e:
        print(f"Error running diagnostics: {e}")


if __name__ == "__main__":
    main()
