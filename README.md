# Codex sandbox PC bootstrap

## Requirements

- Debian with XFCE.
- Root access and an internet connection to GitHub, nodejs.org, the npm registry, and the system package repositories.
- A GitHub account with at least one public SSH authentication key you want to authorize for `codex`.
- For first-time Codex login, a browser and a ChatGPT account with device code login enabled. If needed, enable it in your ChatGPT security settings or ask your workspace admin to enable it.

## Run

On the Debian machine, log in as `root` or open a root shell with `su -`. If your account already has sudo access, you can use `sudo -i`.

```sh
apt-get update
apt-get install -y ca-certificates git ansible python3-apt

git clone https://github.com/11philip22/codex-bootstrap.git
cd codex-bootstrap
ansible-playbook bootstrap.yml
```

When prompted, enter your GitHub username, then enter and confirm the shared Linux and Samba password for `codex`.

Reruns add new GitHub SSH keys and retain existing keys and passwords. To change the password, set `codex_password` in an Ansible Vault file and run `ansible-playbook bootstrap.yml -e @secrets.yml --ask-vault-pass`.

If Codex prompts for login, open the displayed URL in your browser and enter the one-time code.

Sign in to XFCE as `codex` and connect Deskflow to your other computer. To enable automatic startup, run this from the repository as root.

```sh
ansible-playbook deskflow.yml
```

On reboot, Deskflow starts as `codex` with its saved settings. At the lock screen, type the `codex` password and press Enter to unlock XFCE.

To update, run both playbooks from the updated checkout, then sign back into the Deskflow session.

```sh
ansible-playbook bootstrap.yml deskflow.yml
```
