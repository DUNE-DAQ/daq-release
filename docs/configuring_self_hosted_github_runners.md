These instructions assume you're setting up a Fermilab-owned, SLAM-managed server for running DUNE DAQ GitHub Actions as a service. The last successful test of these instructions was in December 2026 for the `dune-fnal-build0X` machines.
# Initial Server Setup
The initial setup should be handled by a service desk ticket routed to SLAM. Make sure to request
- `docker-ce` with `docker buildx` installed. As of Dec. 15, 2026, there is no way around this. GitHub Actions is currently hard-coded to only work with a Docker socket. See [this ancient PR](https://github.com/actions/runner/pull/1754) for details. Multiple attempts at workarounds using `podman` have been unsuccessful.
- A shared user account (e.g., `github`) with access to the Docker socket and systemd linger enabled
- If you're configuring multiple nodes and want shared space between them, request a ceph volume. This will likely trigger a separate ticket.
- Request that `numad`, if installed, be disabled. `numad`'s attempts at memory management can interfere with CPU pinning during our integration tests, leading to flaky behavior.

Once you can `ssh` into the machine as the `github` user, you're ready to proceed to systemd user service configuration.

# Configure the Runner as a systemd User Service

First, determine whether your runner needs to be configured at the organization level (org level) or the repository level (repo level). A repo-level runner can only be used in that repo. If you want a runner to be used in multiple repos, or have it added to a runner group, it has to be org-level. Org-level runners can only be in one group at a time.

To create a new self-hosted runner, In your org or repo page, click **Settings → Actions → Runners → New runner  → New self-hosted** runner page, and follow the instructions up to the point where you run the `config.sh` script:
```bash
./config.sh --url <url> --token <token>
```

While configuring, add descriptive labels that can be used by workflows to target your machine(s). For example, `dune-fnal-build01` has a label `alma10` so that we can use it for workflows which require alma10. You can always add more labels by clicking the gear icon under "Labels" in the runner settings page.

The runner setup instructions will also say to run using `run.sh`. You can use this as a quick check, but to make the runner persist, we'll configure it as a [systemd user service](https://docs.github.com/en/actions/how-tos/manage-runners/self-hosted-runners/configure-the-application). To do so, create `~/.config/systemd/user/actions-runner.service` with the following content:
```ini
[Unit]
Description=GitHub Actions Runner (optional: specify node here)

[Service]
WorkingDirectory=%h/actions-runner
ExecStart=%h/actions-runner/run.sh
Restart=always
KillMode=process
KillSignal=SIGTERM
TimeoutStopSec=5min

[Install]
WantedBy=default.target
```
Note that `%h` stands for the home directory. Change the path if your `run.sh` lives elsewhere.

Now, enable the service:
```bash
systemctl --user daemon-reload
systemctl --user enable --now actions-runner
```

And verify it with
```bash
systemctl --user status actions-runner        # expect: active (running)
journalctl --user -u actions-runner -n 20     # expect: "Listening for Jobs"
```

On GitHub, go to the org's **Settings → Actions → Runners**. The runner should show as **Idle**.
# Creating an ssh keytab file
For publishing to CVMFS, the nightly build action needs to be able to `ssh` into a publisher node from your machine using a Kerberos keytab file. Best practice for this is to open a Service Desk ticket using [this form](https://fermi.servicenowservices.com/com.glideapp.servicecatalog_cat_item_view.do?v=1&sysparm_id=9a0304dee4809000863885ce73245e77&sysparm_link_parent=a5a8218af15014008638c2db58a72314&sysparm_catalog=e0d08b13c3330100c8b837659bba8fb4&sysparm_catalog_view=catalog_default&sysparm_view=catalog_default). You can mostly leave the form as is. Under "If Host and FTP Principals is checked", put the full Kerberos principal(s) you're requesting. If, for example, requesting keytabs on `myhost01` and `myhost02`, enter
```bash
nightly-build/dune/daq.dunescience.org/myhost01@FNAL.GOV and nightly-build/dune/daq.dunescience.org/myhost02@FNAL.GOV
```

The supervisor entered into the form will need to approve as well.

You'll get an email response from a script saying your new principal has been added. This email contains the information you'll need to construct your temporary Kerberos password used to create the keytab file. This password follows Fermilab's password policy, which is not included here for security reasons. If you don't know the password, ask the service desk.

Once you know the password, you can create the keytab file. SLAM-managed machines have a tool called `makehostkeys` that will create it for you. Run `makehostkeys --help` to see its usage. Continuing the above example of creating a keytab on `myhost01`, you'd run
```bash
makehostkeys -n myhost01.fnal.gov -s nightly-build/dune/daq.dunescience.org -k daq-nightly.keytab
```

You'll be prompted for your temporary password. Once this command runs successfully, you should see `daq-nightly.keytab` in your home area. To verify it, run
```bash
klist -k -t ~/daq-nightly.keytab
```

If you encounter problems along the way, ask for help on your service desk ticket.
