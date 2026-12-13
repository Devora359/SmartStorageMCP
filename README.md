# Smart Storage MCP

## Project Description

A Python-based Model Context Protocol (MCP) server for analyzing disk storage and identifying potential opportunities to free up space.

## Features

- Disk space analysis.
- Large file detection.
- Folder size calculation.
- Duplicate file detection using SHA-256.
- Hebrew console display.
- MCP communication through STDIO.

## Installation

```bash
python -m venv .venv
```

Activate the virtual environment on Windows:

```powershell
.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Running the Project

Start the MCP server:

```bash
python server.py
```

Run the console display:

```bash
python display.py
```

## Available MCP Tools

| Tool | Description |
|---|---|
| get_disk_space | Check available disk space |
| find_large_files | Find large files |
| get_folder_size | Calculate folder sizes |
| find_duplicate_files | Detect duplicate files |

## Testing

The server was tested using MCP Inspector.

Large duplicate-file scans may require an increased request timeout.

## Safety

All tools perform read-only operations. No files are automatically deleted or modified.