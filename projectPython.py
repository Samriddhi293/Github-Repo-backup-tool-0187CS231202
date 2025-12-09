import requests # Used for making HTTP requests (talking to the GitHub API)
import json     # Used for working with JSON data format
import os       # Used for interacting with the operating system (paths, directories)
import shutil   # Used for high-level file operations (creating ZIP archives, cleaning up)
import sys      # Used to exit the program gracefully after a critical error
from datetime import datetime # Used to create a unique timestamp for the backup folder


GITHUB_USERNAME = "Samriddhi293" 
# GITHUB_TOKEN = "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" 


GITHUB_API_BASE_URL = "https://api.github.com"

NOW = datetime.now().strftime("%Y%m%d_%H%M%S")
BACKUP_DIR_NAME = f"github_backup_{NOW}"
JSON_FILENAME = "repositories_list.json"


def fetch_repos(username, token):
    print(f"-> Attempting to fetch repositories for user: {username}")
   
    auth = (username, token)
    
    all_repos = []
    page = 1

    while True:
        
        url = f"{GITHUB_API_BASE_URL}/users/{username}/repos"
        
        params = {
            'per_page': 100, 
            'page': page,    
            'type': 'public'
        }
        
        try:
            
            response = requests.get(url, auth=auth, params=params)
            
            
            response.raise_for_status() 

            
            repos = response.json()
           
            if not repos:
                break 

            
            all_repos.extend(repos)
            print(f"   Fetched page {page} with {len(repos)} repositories.")
            page += 1 

        except requests.exceptions.HTTPError as e:
            print(f"CRITICAL API ERROR: HTTP {response.status_code}")
            sys.exit(f"Exiting: Check your GITHUB_TOKEN and username. Details: {e}")
        except requests.exceptions.RequestException as e:
            sys.exit(f"Exiting due to network error: {e}")
            
    print(f"-> Successfully fetched a total of {len(all_repos)} repositories.")
    return all_repos

def save_repo_list(repos, backup_path):
    
    full_path = os.path.join(backup_path, JSON_FILENAME)
    
    try:
        print(f"-> Saving repository list to {JSON_FILENAME}...")
        
        simplified_repos = [
            {
                "name": repo.get('name'),
                "html_url": repo.get('html_url'),
                "private": repo.get('private'),
                "language": repo.get('language'),
                "stars": repo.get('stargazers_count'),
                "updated_at": repo.get('updated_at'),
            } for repo in repos
        ]

        with open(full_path, 'w', encoding='utf-8') as f:
            
            json.dump(simplified_repos, f, ensure_ascii=False, indent=4)
            
        print(f"-> Repository list saved successfully to: {full_path}")
        return full_path
    
    except IOError as e:
        sys.exit(f"!!! File system error while writing JSON: {e}")

def archive_backup(backup_path):
    
    print("-> Creating ZIP archive of the backup directory...")

    base_dir = os.path.dirname(os.path.abspath(backup_path)) 
  
    archive_name = os.path.basename(backup_path) 

    try:
        
        archive_filepath = shutil.make_archive(
            base_name=archive_name, 
            format='zip', 
            root_dir=base_dir, 
            base_dir=archive_name
        )
        print(f"-> Backup archived successfully at: {archive_filepath}")
        return archive_filepath
        
    except shutil.Error as e:
        sys.exit(f"!!! Error creating archive: {e}")


def main():
    
    if GITHUB_USERNAME == "YourGitHubUsername" or GITHUB_TOKEN == "your_personal_access_token_here":
        sys.exit("!!! ERROR: Please update GITHUB_USERNAME and GITHUB_TOKEN constants in the script before running.")
        
    
    current_script_dir = os.path.dirname(os.path.abspath(__file__))
    backup_path = os.path.join(current_script_dir, BACKUP_DIR_NAME)
    
    
    try:
        
        os.makedirs(backup_path, exist_ok=True)
        print(f"-> Created backup directory: {BACKUP_DIR_NAME}")
        
        
        repos = fetch_repos(GITHUB_USERNAME, GITHUB_TOKEN)
        
        if not repos:
            print("No repositories found. Exiting.")
            return

        
        save_repo_list(repos, backup_path)
        
        
        archive_path = archive_backup(os.path.abspath(backup_path))
        
        print("\n--- Process Complete ---")
        print(f"Full backup ZIP file: {archive_path}")

    except Exception as e:
        
        sys.exit(f"An unexpected error occurred during main execution: {e}")
        
    
    finally:
        
        if 'archive_path' in locals() and os.path.exists(backup_path):
            print(f"\n-> Cleaning up temporary directory: {BACKUP_DIR_NAME}")
            try:
                shutil.rmtree(backup_path)
                print("   Cleanup successful.")
            except OSError as e:
                print(f"   Could not remove directory {backup_path}. Error: {e}")


if __name__ == "__main__":
    main()
    
    