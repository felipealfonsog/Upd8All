import os
import sys
import getpass
import subprocess

# Function to print the welcome message
def print_welcome_message():
    print("""
Welcome to the Upd8All Updater ⚙
=======================================
Description: Upd8All is a versatile and comprehensive package update tool meticulously 
crafted to cater to the needs of Arch Linux users. No more worries about sudo, and continuous 
updating of the system with pacman, yay, and brew.
-------------------------------------------------------------------------------------
Creator/Engineer: Felipe Alfonso Gonzalez - github.com/felipealfonsog - f.alfonso@res-ear.ch
License: BSD 3-Clause (Restrictive: Ask about it)
Developed with love from Chile.
*************************************************************************************
Default: Pacman, Yay, and Brew will be updated.
Press Enter to proceed or use the menu to modify.
""")

def run_update(command, **environment):
    # Inherit stdout and stderr so long builds show progress immediately.
    try:
        subprocess.run(
            command, check=True, stdin=subprocess.DEVNULL,
            env={**os.environ, "GIT_TERMINAL_PROMPT": "0", **environment},
        )
    except (OSError, subprocess.CalledProcessError) as error:
        print(f"Update failed: {error}", file=sys.stderr)
        return False
    return True


def validate_sudo(password):
    # Only sudo receives the password, even when credentials are cached.
    try:
        subprocess.run(["sudo", "-S", "-p", "", "-v"], check=True,
                       input=password + "\n", text=True)
    except (OSError, subprocess.CalledProcessError) as error:
        print(f"Sudo authentication failed: {error}", file=sys.stderr)
        return False
    return True


def update_pacman(sudo_password):
    print("\nUpdating Pacman packages...", flush=True)
    if not validate_sudo(sudo_password) or not run_update(
        ["sudo", "-n", "pacman", "-Syu", "--noconfirm"]
    ):
        sys.exit(1)


def update_yay(sudo_password):
    print("\nUpdating AUR packages with Yay...", flush=True)
    return validate_sudo(sudo_password) and run_update([
        "yay", "-Syu", "--noconfirm", "--sudoloop", "--sudoflags=-n",
        "--answerclean", "None", "--answerdiff", "None",
        "--answerupgrade", "None",
    ])


def update_brew():
    print("\nUpdating packages with Homebrew...", flush=True)
    for action in ("update", "upgrade"):
        if not run_update(["brew", action], HOMEBREW_NO_ASK="1",
                          HOMEBREW_NO_AUTO_UPDATE="1"):
            return False
    return True


# Function to display the menu and get user choice
def display_menu(yay_active, brew_active):
    print("\nSelect an option to configure Upd8All:")
    print("1. Update Pacman packages (active: yes)")
    print("2. Activate Update AUR packages with Yay (active: yes)" if yay_active else "2. Activate Update AUR packages with Yay (active: no)")
    print("3. Activate Homebrew packages (active: yes)" if brew_active else "3. Activate Homebrew packages (active: no)")
    print("4. Update all packages (default: press Enter)")
    print("5. Exit")
    
    choice = input("Enter your choice (1-5) - If you are ready to continue just press Enter -: ")
    return choice.strip()

# Function to save configuration
def save_configuration(yay_active, brew_active):
    config_dir = os.path.expanduser("~/.upd8allconfig")
    os.makedirs(config_dir, exist_ok=True)
    
    config_file = os.path.join(config_dir, "config.cfg")
    with open(config_file, "w") as f:
        f.write(f"yay_active={'yes' if yay_active else 'no'}\n")
        f.write(f"brew_active={'yes' if brew_active else 'no'}\n")

# Function to load configuration
def load_configuration():
    config_dir = os.path.expanduser("~/.upd8allconfig")
    config_file = os.path.join(config_dir, "config.cfg")

    # Default values
    yay_active = True
    brew_active = True
    
    if os.path.exists(config_file):
        with open(config_file, "r") as f:
            for line in f:
                if "yay_active" in line:
                    yay_active = line.split('=')[1].strip() == 'yes'
                elif "brew_active" in line:
                    brew_active = line.split('=')[1].strip() == 'yes'
    
    return yay_active, brew_active

# Main function to run the update process
def main():
    # Print welcome message
    print_welcome_message()

    # Load previous configuration
    yay_active, brew_active = load_configuration()

    # Request sudo password at the start of the program
    while True:
        sudo_password = getpass.getpass(prompt="Enter your sudo password (press 'q' to quit): ")
        if sudo_password.lower() == 'q':
            print("Exiting the updater. Goodbye!")
            sys.exit(0)  # Exit the program immediately
        elif sudo_password:  # Check if password is not empty
            break
        else:
            print("Sudo password is required to continue. Please try again.")

    print()  # Add a newline after entering the password

    while True:
        choice = display_menu(yay_active, brew_active)

        if choice == '1':
            update_pacman(sudo_password)  # Update Pacman
        elif choice == '2':
            yay_active = not yay_active  # Toggle Yay activation
            status = "activated" if yay_active else "deactivated"
            print(f"Yay packages have been {status}.")
        elif choice == '3':
            brew_active = not brew_active  # Toggle Brew activation
            status = "activated" if brew_active else "deactivated"
            print(f"Homebrew packages have been {status}.")
        elif choice == '4' or choice == '':
            update_pacman(sudo_password)  # Always update Pacman
            failures = []
            if yay_active and not update_yay(sudo_password):
                failures.append("Yay")
            if brew_active and not update_brew():
                failures.append("Homebrew")
            save_configuration(yay_active, brew_active)
            if failures:
                print("Failed updates: " + ", ".join(failures), file=sys.stderr)
                sys.exit(1)
            print("\nAll packages have been updated.")
            print("Exiting the updater. Goodbye!")
            sys.exit(0)
        elif choice == '5':
            save_configuration(yay_active, brew_active)  # Save the configuration before exiting
            print("Exiting the updater. Goodbye!")
            sys.exit(0)
        else:
            print("Invalid choice. Please try again.")

if __name__ == "__main__":
    main()
