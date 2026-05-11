# Assignment 3 – Multi-Language Programming Tasks

Three independent programming tasks covering Python, C++, and Java.

---

## Repository Structure

```
assignment3/
├── task1_python/          # Task 1 – Hardware Info Utility (Python)
│   ├── host_info.py       # Abstract base class
│   ├── linux_host.py      # Linux implementation
│   ├── windows_host.py    # Windows implementation
│   └── main.py            # Entry point
│
├── task2_cpp/             # Task 2 – Inventory Filter (C++)
│   ├── inventory_filter.cpp
│   └── inventory.json     # Sample input file
│
└── task3_java/            # Task 3 – Log File Parser (Java)
    ├── Log_19_10_17_11_42_01.log   # Sample log file
    └── logparser/
        ├── LogEntry.java
        ├── LogParser.java
        ├── LogParserException.java
        └── Main.java
```

---

## Task 1 – Hardware Info Utility (Python)

### What it does
Detects the current operating system, instantiates the appropriate host class (`LinuxHost` or `WindowsHost`), queries hardware details through OS-level calls, and prints the result as JSON.

### Prerequisites
- Python 3.7 or later
- *(Optional)* `psutil` library – used as a fallback if system commands are unavailable:
  ```bash
  pip install psutil
  ```

### How to run
```bash
cd task1_python
python3 main.py
```

### Expected output (Linux example)
```json
{
    "hostname": "my-machine",
    "ip": "192.168.1.10",
    "cpu": "Intel(R) Core(TM) i7-8750H CPU @ 2.20GHz",
    "memory": "15.55 GB",
    "disk_size": "476G"
}
```

---

## Task 2 – Inventory Filter (C++)

### What it does
Reads `inventory.json` and filters host entries based on a command-line argument:

| Argument   | Behaviour                                      |
|------------|------------------------------------------------|
| `memory`   | Prints the host with the highest RAM           |
| `cpu`      | Prints the host with the highest CPU speed     |
| `linux`    | Prints all hosts running Linux                 |
| `windows`  | Prints all hosts running Windows               |

Raises an exception (exits with a non-zero code) if the argument is missing or unrecognised.

### Prerequisites
- A C++17-compatible compiler:
  - **Linux/macOS:** `g++` (GCC 7+) or `clang++`
  - **Windows:** MSVC 2017+, MinGW-w64, or Clang

### Build
```bash
cd task2_cpp
g++ -std=c++17 -o inventory_filter inventory_filter.cpp
```

On Windows with MSVC (Developer Command Prompt):
```cmd
cl /std:c++17 /EHsc inventory_filter.cpp /Fe:inventory_filter.exe
```

### How to run
Make sure `inventory.json` is in the same directory as the executable.

```bash
./inventory_filter memory
./inventory_filter cpu
./inventory_filter linux
./inventory_filter windows
```

### Expected output examples

```
$ ./inventory_filter memory
Host with maximum memory:
  IP     : 10.217.09.24
  OS     : Linux
  Memory : 16GB
  CPU    : 1Ghz
  Disk   : 100GB
```

```
$ ./inventory_filter linux
Hosts running Linux:
  IP     : 10.217.09.21
  OS     : Linux
  Memory : 2GB
  CPU    : 2.6Ghz
  Disk   : 200GB

  IP     : 10.217.09.24
  OS     : Linux
  Memory : 16GB
  CPU    : 1Ghz
  Disk   : 100GB
```

---

## Task 3 – Log File Parser (Java)

### What it does
Parses a structured log file and displays the **most recently added** entries that match the specified log level(s). Reads the file in order, then scans from the bottom upward so results reflect recency.

### Usage
```
java -cp . logparser.Main <file_path> [num_lines] [levels]
```

| Parameter   | Required | Default  | Description                                        |
|-------------|----------|----------|----------------------------------------------------|
| `file_path` | Yes      | –        | Path to the log file                               |
| `num_lines` | No       | `10`     | Maximum number of matching entries to display      |
| `levels`    | No       | `error`  | Comma-separated log levels: `error,warning,info,debug` |

### Prerequisites
- Java 11 or later (JDK)
  - **Ubuntu/Debian:** `sudo apt install default-jdk`
  - **macOS:** `brew install openjdk`
  - **Windows:** Download from https://adoptium.net

### Build
```bash
cd task3_java
javac logparser/*.java
```

### How to run
```bash
# Default: 10 most recent error entries
java -cp . logparser.Main Log_19_10_17_11_42_01.log

# 5 most recent info entries
java -cp . logparser.Main Log_19_10_17_11_42_01.log 5 info

# 3 most recent debug or warning entries
java -cp . logparser.Main Log_19_10_17_11_42_01.log 3 debug,warning

# 20 most recent error or info entries
java -cp . logparser.Main Log_19_10_17_11_42_01.log 20 error,info
```

### Error handling
- Non-existent file path → prints `[Error] File not found: ...` and exits with code 1
- Invalid log level      → prints `[Error] Invalid log level: ...` and exits with code 1

---

## Quick-Start Summary

```bash
# Task 1 (Python)
cd task1_python && python3 main.py

# Task 2 (C++)
cd task2_cpp
g++ -std=c++17 -o inventory_filter inventory_filter.cpp
./inventory_filter memory

# Task 3 (Java)
cd task3_java
javac logparser/*.java
java -cp . logparser.Main Log_19_10_17_11_42_01.log 10 error,info
```
