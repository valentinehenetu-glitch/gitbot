# GitBot

A lightweight, automated command-line utility to instantly turn any local folder into a private GitHub repository, commit all changes, and push them to GitHub.

## Features

- **Auto-Initialization:** Automatically initializes a Git repository in the current folder if one doesn't exist.
- **Auto-Cloud Creation:** Automatically creates a matching private repository on your GitHub account if it doesn't exist.
- **Smart Remotes:** Configures and updates remote authentication securely using your token.
- **One-Command Sync:** Stages, commits, and pushes all changes in one step.
- **Clipboard integration:** Automatically copies the repository link to your clipboard upon completion.

## Setup

1. **Install Dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Configure your GitHub Token:**
   Create a `.env` file in the same directory as `git_bot.py`:
   ```env
   GITHUB_TOKEN=your_personal_access_token_here
   ```
   *Note: Ensure your token has `repo` scope permissions.*

3. **Configure the CLI Command (Windows):**
   Update `gitbot.bat` with the correct absolute path to your `git_bot.py` file:
   ```cmd
   @echo off
   python "C:\path\to\your\bin\git_bot.py" %*
   ```
   Add the folder containing `gitbot.bat` to your system's `PATH` environment variable to run it from anywhere.

## Usage

Navigate to any directory you want to sync and run:
```bash
gitbot "Your commit message"
```
