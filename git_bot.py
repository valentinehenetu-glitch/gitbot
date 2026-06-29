import os
import sys
import time
import requests
from git import Repo
from git.exc import InvalidGitRepositoryError, NoSuchPathError

# Force console output to support unicode emojis on Windows
if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')
if sys.stderr.encoding != 'utf-8':
    sys.stderr.reconfigure(encoding='utf-8')

# ─── Configuration ───────────────────────────────────────────────
# Token is loaded from .env file in the same directory as this script.
# Never hardcode tokens in source code.

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PATH_TO_REPO = os.getcwd()  # Target the folder where the command is run
PROJECT_NAME = os.path.basename(PATH_TO_REPO)


def _load_token():
    """Reads GITHUB_TOKEN from the .env file next to this script."""
    # Look for .env next to the script itself, not the repository being pushed
    env_path = os.path.join(SCRIPT_DIR, ".env")
    if not os.path.exists(env_path):
        raise FileNotFoundError(
            f"Missing .env file! Create one next to git_bot.py at:\n{env_path}\n"
            "with: GITHUB_TOKEN=ghp_your_token_here"
        )
    with open(env_path, "r") as f:
        for line in f:
            line = line.strip()
            if line.startswith("GITHUB_TOKEN="):
                return line.split("=", 1)[1].strip()
    raise ValueError("GITHUB_TOKEN not found in .env file.")


GITHUB_TOKEN = _load_token()


def get_github_username():
    """Fetches your GitHub username using your token."""
    resp = requests.get(
        "https://api.github.com/user",
        headers={"Authorization": f"token {GITHUB_TOKEN}"},
        timeout=15,
    )
    if resp.status_code == 200:
        return resp.json()["login"]
    raise Exception("Could not authenticate with GitHub token. Check your key!")


def create_github_repo(repo_name):
    """Creates a new private repository on GitHub via the API."""
    print(f"🌐 GitBot Cloud: Creating private repo '{repo_name}' on GitHub...")
    resp = requests.post(
        "https://api.github.com/user/repos",
        json={"name": repo_name, "private": True, "auto_init": False},
        headers={
            "Authorization": f"token {GITHUB_TOKEN}",
            "Accept": "application/vnd.github.v3+json",
        },
        timeout=15,
    )

    if resp.status_code == 201:
        print("✅ GitBot Cloud: Remote repository created!")
        return resp.json()["clone_url"]

    if resp.status_code == 422:
        # Already exists on GitHub — just link to it
        username = get_github_username()
        print("ℹ️  GitBot Cloud: Repo already exists on GitHub. Linking...")
        return f"https://github.com/{username}/{repo_name}.git"

    raise Exception(f"Failed to create repo: {resp.status_code} — {resp.text}")


def push_to_github():
    try:
        print(f"🤖 GitBot: Analyzing project '{PROJECT_NAME}'...")

        # 1. Initialize local git repo if missing
        try:
            repo = Repo(PATH_TO_REPO)
        except (InvalidGitRepositoryError, NoSuchPathError):
            print("🗂️  GitBot: No local repo found. Initializing...")
            repo = Repo.init(PATH_TO_REPO)
            repo.git.checkout("-b", "main")

        # 2. Link to GitHub remote or repair it
        clone_url = create_github_repo(PROJECT_NAME)
        username = get_github_username()
        auth_url = clone_url.replace("https://", f"https://{username}:{GITHUB_TOKEN}@")

        try:
            origin = repo.remote(name="origin")
            if auth_url not in origin.url:
                print("🔧 GitBot: Existing remote mismatch detected. Updating origin URL...")
                origin.set_url(auth_url)
        except ValueError:
            origin = repo.create_remote("origin", auth_url)

        # 3. Detect active branch
        try:
            branch = repo.active_branch.name
        except TypeError:
            # HEAD is detached or repo is brand new with no commits
            branch = "main"

        # 4. Check for changes
        if not repo.is_dirty(untracked_files=True) and repo.head.is_valid():
            print("🤖 GitBot: Everything is up to date!")
            return

        # 5. Commit message (Check for CLI arguments first)
        import sys
        
        print("\n🤖 GitBot: Changes detected!")
        if len(sys.argv) > 1:
            msg = " ".join(sys.argv[1:]).strip()
            print(f"📝 Commit message (from arguments): {msg}")
        else:
            msg = input("📝 Commit message (Enter for default): ").strip()
            
        if not msg:
            msg = f"Automated sync for {PROJECT_NAME}"

        # 6. Stage → Commit → Push
        print("🤖 GitBot: Staging files...")
        repo.git.add(A=True)

        print("🤖 GitBot: Committing...")
        repo.index.commit(msg)

        print(f"🤖 GitBot: Pushing to origin/{branch}...")
        push_info = origin.push(refspec=f"{branch}:{branch}")

        # Check for push errors
        for info in push_info:
            if info.flags & info.ERROR:
                raise Exception(f"Push failed: {info.summary}")

        # 7. Print Repository URL and copy to clipboard
        public_url = clone_url
        if public_url.endswith(".git"):
            public_url = public_url[:-4]
            
        print(f"🚀 GitBot: Done! '{PROJECT_NAME}' is synced on GitHub.")
        print(f"🔗 Repository Link: {public_url}")
        
        try:
            import subprocess
            subprocess.run(
                ["powershell", "-NoProfile", "-Command", f"Set-Clipboard -Value '{public_url}'"],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL
            )
            print("📋 Link copied to your clipboard!")
        except Exception:
            pass

    except FileNotFoundError as e:
        print(f"❌ GitBot Config Error: {e}")
    except Exception as e:
        print(f"❌ GitBot Error: {e}")


if __name__ == "__main__":
    push_to_github()
    time.sleep(5)
