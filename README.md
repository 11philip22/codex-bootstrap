# Codex sandbox PC bootstrap

## Requirements

- Debian with XFCE.
- Root access and an internet connection to GitHub, nodejs.org, the npm registry, Flathub, and the system package repositories.
- A GitHub account with at least one public SSH authentication key you want to authorize for `codex`.
- The optional GitLab CI runner VM requires KVM and network access to the Incus image server, Ubuntu package repositories, and Docker Hub.

## Run

Run the command block below as `root` on the Debian machine.

- If you are logged in as `root`, start with `apt-get update`.
- If you are logged in as a regular user with sudo access, run `sudo -i` first.
- If you are logged in as a regular user without sudo access, run `su -` first and enter the root password.

```sh
apt-get update
apt-get install -y ca-certificates git ansible python3-apt

git clone https://github.com/11philip22/codex-bootstrap.git
cd codex-bootstrap
ansible-playbook bootstrap.yml
```

When prompted, enter your GitHub username, then enter and confirm the shared Linux and Samba password for `codex`.

Reruns add new GitHub SSH keys and retain existing keys and passwords. To change the password, set `codex_password` in an Ansible Vault file and run `ansible-playbook bootstrap.yml -e @secrets.yml --ask-vault-pass`.

Sign in to XFCE as `codex` and connect Deskflow to your other computer. To enable automatic startup, run this from the repository as root.

```sh
ansible-playbook deskflow.yml
```

On reboot, Deskflow starts as `codex` with its saved settings. At the lock screen, type the `codex` password and press Enter to unlock XFCE.

To update a machine using Deskflow automatic startup, run these playbooks from the updated checkout, then sign back into the Deskflow session.

```sh
ansible-playbook bootstrap.yml deskflow.yml
```

After bootstrap, run this command to create or update the optional GitLab CI runner VM.

```sh
ansible-playbook gitlab-runner.yml
```

To register a runner, run the following command and enter your GitLab instance URL and runner authentication token when prompted.

```sh
incus exec runner -- docker exec -it gitlab-runner gitlab-runner register
```

### Installed software

The bootstrap playbook installs the following software.

- **Editor and browser.** VSCodium (`codium`) and Google Chrome Stable (`google-chrome-stable`). XFCE pins VSCodium alongside the terminal and file manager on the top panel.
- **3D graphics.** Blender (`blender`) for modeling, animation and rendering.
- **Codex.** The OpenAI Codex CLI (`@openai/codex`) and the Ponytail plugin. The Codex app server runs as the `codex` user and listens on `127.0.0.1:4500`.
- **Code review.** Alibaba's OpenCodeReview CLI (`ocr`) reviews Git changes from the terminal.
- **Languages and package managers.** Python 3 (`python3`, `python3-dev`, `python3-venv`) with `uv`, Node.js with `npm` and `npx`, Go (`golang-go`), and the Rust toolchain (`rustc`, `cargo`, `rustfmt`, `rust-clippy`).
- **Build and shell tools.** `build-essential`, `clang`, `clang-format`, `cmake`, `pkg-config`, `xz-utils`, `bash-completion`, `curl`, `ripgrep`, `htop` and Neofetch.
- **Containers and virtual machines.** Docker Engine and its CLI (`docker.io`), plus Incus (`incus`) with `dnsmasq-base` and `iptables` for guest networking.
- **File sharing.** Samba (`samba`, `python3-samba`) provides writable `projects` and `home` shares for `codex`, backed by `/srv/projects` and the user's home directory.
- **Terminal.** rxvt-unicode (`rxvt-unicode`) is the default XFCE terminal, with tabs, font resizing and Terminus fonts (`xfonts-terminus`).
- **Desktop utilities.** Deskflow (`deskflow`) shares the keyboard and mouse. `i3lock` handles manual locking, and `x11-xserver-utils` supplies display tools. The optional Deskflow playbook configures LightDM automatic login.
- **XFCE appearance and integration.** Greybird-dark (`greybird-gtk-theme`), elementary Xfce icons (`elementary-xfce-icon-theme`), GTK integration for Qt (`qt5-gtk-platformtheme`, `qt6-gtk-platformtheme`) and Python bindings for the desktop helpers (`python3-gi`, `gir1.2-gtk-3.0`, `gir1.2-xfconf-0`).
