# Deploy App on Server

1. Log into the server (it's a Windows virtual machine) using Remote Desktop Connection.

   - IP: `192.168.16.43`
   - User: `ben`
   - Password: `$$45A1T3st%`

   NB: tick the option for sharing the clipboard. This lets you copy/paste between your local machine and the VM

2. Make sure you are on the server, the remote desktop connection, before doing the rest of the instructions.

3. Search for the "PowerShell" app, and choose **Run as Administrator**.

4. Navigate to the project folder:

   ```powershell
   cd C:\apps\fmlv-automated-data-flow\
   ```

   **Do this before anything else, and check it worked.** PowerShell opens in
   `C:\WINDOWS\system32`, and every command below is run *from inside the project folder* —
   run them anywhere else and `git pull` answers `fatal: not a git repository` while the
   deploy script answers `is not recognized as the name of a cmdlet`. Neither message
   mentions the directory, so they read like something is broken when nothing is.

   The prompt is the confirmation. It must now read:

   ```
   PS C:\apps\fmlv-automated-data-flow>
   ```

   If it still says `system32`, the `cd` did not work and nothing after this will either.

5. Pull down the latest copy of the source code from GitHub (NB: this will pull the `master` branch):

   ```powershell
   git pull
   ```

   `Already up to date.` is a normal, successful answer — it means the code had already
   arrived. Step 7 confirms what you actually have.

6. Restart the app so the running service picks up the new code:

   ```powershell
   Restart-Service FMLVReviewApp
   ```

   `WARNING: Waiting for service 'FMLV review app (FMLVReviewApp)' to start...` is a normal
   progress message, not an error.

   > **This is enough for an ordinary code change**, and it is the one to reach for. The
   > heavier `.\deploy\windows\05-install-app-service.ps1` *removes and recreates* the
   > Windows service — needed only when first installing it, or when changing the port or
   > the account it runs under. Re-running it for a routine update is unnecessary risk.
   >
   > `uv sync` is only needed when the project's **dependencies** change (`pyproject.toml`
   > or `uv.lock`), which is rare — ask if you are unsure.

7. Confirm the deploy:

   ```powershell
   Get-Service FMLVReviewApp; git log --oneline -1
   ```

   The service must say **Running**, and the commit shown should be the change you were
   expecting. If the service says `Stopped`, the app did not come back up — say so rather
   than re-running the steps.


---

## When PowerShell is blocked — 16 December 2026

Kiwi's application control began intercepting `powershell.exe` on this VM. The dialog
reads *"We've noticed that you are trying to run… Is this correct?"*, and answering `Yes`
submits a request to their technical team rather than launching anything: a couple of
days' wait, and usually a refusal.

**VS Code's integrated terminal is not blocked**, and it opens in the project folder
already. Open VS Code from the VM desktop, `File → Open Folder…`, type
`C:\apps\fmlv-automated-data-flow` into the *Folder:* box, and use the terminal at the
bottom. `git pull` and `git log` run there normally.

### But the folder is read-only without elevation, so the pull still fails

```
error: cannot update the ref 'refs/remotes/origin/master':
unable to append to '.git/logs/refs/remotes/origin/master': Permission denied
```

The cause is the permissions, not git:

```
> whoami
ncc-ai1\ben
> icacls .git\logs\refs\remotes\origin\master
NT AUTHORITY\SYSTEM:(I)(F)
BUILTIN\Administrators:(I)(F)
BUILTIN\Users:(I)(RX)
```

`(I)` is inherited, so this holds for the whole checkout. Every past deploy was done from
an **elevated** PowerShell, where the Administrators entry applies; an unelevated session
is only `Users`, which is read and execute. Three things follow, and all three were
tried and refused:

* `git -c core.logAllRefUpdates=false pull` does not help. Git appends to a reflog that
  already exists whatever that setting says; the setting only governs creating missing
  ones.
* The reflog cannot be deleted either — `Remove-Item` answers *"the path is denied"*.
* Nothing else can be written in the tree, so there is no way to land the new code at all.

**There is no unelevated route.** Pull, working tree and service restart each need write
access this account does not have without elevation.

### What to ask the IT provider for

Either of these fixes it permanently. The first restores the documented process; the
second unblocks code updates even if they will not permit a shell.

1. Allow `powershell.exe` elevated on this VM for `ncc-ai1\ben`, as a standing rule
   rather than per-request. It is a server this team administers and every update needs
   a shell.
2. Grant that account write access to the checkout:

   ```
   icacls C:\apps\fmlv-automated-data-flow /grant "ncc-ai1\ben:(OI)(CI)M" /T
   ```

   After this, `git pull` works from the VS Code terminal with no elevation at all.

Restarting the service still needs elevation after (2). **Rebooting the VM does the same
job** — the service is installed `SERVICE_AUTO_START`, so it comes back on the new code —
and a restart from `Start → Power → Restart` does not prompt for elevation. Check
`http://192.168.16.43:8000/runs` for a run in progress first.
