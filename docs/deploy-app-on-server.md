# Deploy App on Server

1. Log into the server (it's a Windows virtual machine) using Remote Desktop Connection.

   - IP: `192.168.16.43`
   - User: `ben`
   - Password: `$$45A1T3st%`

   NB: tick the option for sharing the clipboard. This lets you copy/paste between your local machine and the VM

2. Make sure you are on the server, the remote desktop connection, before doing the rest of the instructions.

3. **Maximise the Remote Desktop window first.** This is not housekeeping — it is the
   step that makes the rest work.

   With the window at less than full screen there are two taskbars on the screen, your
   laptop's and the server's, each with its own Start button. Clicking the wrong one
   launches PowerShell **on your own laptop**, where elevation has been blocked by the IT
   provider for a long time. You then get Kiwi's *"We've noticed that you are trying to
   run"* dialog and no shell — and it looks exactly like a block on the server, because
   the dialog appears over the Remote Desktop window.

   This has cost two evenings so far. Maximise the window, and the Start button at the
   bottom of the screen is the server's.

4. Use the **FMLV PowerShell** shortcut on the desktop, not the Start menu's PowerShell.

   The Start-menu shortcut carries a custom 16-colour table — the console was recoloured
   to mark the server out — and the result is unreadable: the first word of every command
   is drawn in a colour that matches the background, so `git pull` appears as a blank box
   with `pull` floating in it. The colour table lives inside the `.lnk` file and
   overrides the console defaults, the registry and anything a profile sets, so there is
   nothing to fix in PowerShell itself.

   **FMLV PowerShell** is a plain shortcut to the same executable with no colour table,
   already marked run-as-administrator. If it is ever missing, two commands rebuild it:

   ```powershell
   $s = (New-Object -ComObject WScript.Shell).CreateShortcut("$env:USERPROFILE\Desktop\FMLV PowerShell.lnk"); $s.TargetPath = "$env:SystemRoot\System32\WindowsPowerShell\v1.0\powershell.exe"; $s.Save()
   $p = "$env:USERPROFILE\Desktop\FMLV PowerShell.lnk"; $b = [IO.File]::ReadAllBytes($p); $b[0x15] = $b[0x15] -bor 0x20; [IO.File]::WriteAllBytes($p, $b)
   ```

   The second line is what sets run-as-administrator; there is no way to tick that box
   through the shortcut API.

   The wallpaper reads THIS IS THE AI SERVER, which does the same job as the recoloured
   console without breaking anything that writes in colour.

   The title bar must read **Administrator: Windows PowerShell**. If it does not, you
   have an ordinary shell and the pull will be refused — see the permissions section
   below.

5. Navigate to the project folder:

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

   **A profile can do this step for you.** A shortcut's "Start in" folder is ignored by
   *Run as administrator*, which always opens in `system32`, but a PowerShell profile runs
   whatever way the shell was launched. One line, pasted once, and every future shell
   opens in the project folder:

   ```powershell
   Set-Content -Path $PROFILE.CurrentUserAllHosts -Encoding utf8 -Value 'if (Test-Path "C:\apps\fmlv-automated-data-flow") { Set-Location "C:\apps\fmlv-automated-data-flow" }'
   ```

   Keep the `Test-Path` guard. Unelevated, that folder is invisible to the account, so
   without it every shell you open for anything else starts with a red error.

6. Pull down the latest copy of the source code from GitHub (NB: this will pull the `master` branch):

   ```powershell
   git pull
   ```

   `Already up to date.` is a normal, successful answer — it means the code had already
   arrived. Step 8 confirms what you actually have.

7. Restart the app so the running service picks up the new code:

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

8. Confirm the deploy:

   ```powershell
   Get-Service FMLVReviewApp; git log --oneline -1
   ```

   The service must say **Running**, and the commit shown should be the change you were
   expecting. If the service says `Stopped`, the app did not come back up — say so rather
   than re-running the steps.


---

## When PowerShell looks blocked — 16-17 December 2026

**Resolved: it was the laptop's PowerShell, not the server's.** Kiwi's application
control has never intercepted `powershell.exe` on this VM, and elevation there works
exactly as step 4 describes. What happened twice is the Start button described in step 3.
Read that step before concluding anything from a Kiwi dialog, and do not raise it with
the IT provider until you have seen the dialog appear with the Remote Desktop window
maximised.

The rest of this section is what was learned while chasing it. It is still true, and
still worth having, because it describes what an **unelevated** session can and cannot do
on that machine.

**VS Code's integrated terminal is not blocked**, and it opens in the project folder
already. Open VS Code from the VM desktop, `File → Open Folder…`, type
`C:\apps\fmlv-automated-data-flow` into the *Folder:* box, and use the terminal at the
bottom. `git pull` and `git log` run there normally — but see below: unelevated, the pull
is refused.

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

`ben` *is* a local administrator here, which is worth knowing before raising it:

```
> whoami /groups | Select-String "Administrators"
BUILTIN\Administrators   Alias   S-1-5-32-544   Group used for deny only
```

*Group used for deny only* is UAC filtering the membership out of the token. The rights
exist on the account; what is blocked is ever picking them up. So this is not a request
for new privileges — it is a request to stop intercepting the ones already granted.

### What to ask the IT provider for — not needed, kept for the day it is

**Nothing was ever asked for, and nothing needs to be.** Elevation on this VM works. Both
asks below were drafted while the block was believed to be on the server, and they are
kept only in case a real one ever appears. Do not send either without first confirming
the Kiwi dialog appears with the Remote Desktop window maximised.

1. Allow `powershell.exe` elevated on this VM for `ncc-ai1\ben`, as a standing rule
   rather than per-request. It is a server this team administers and every update needs
   a shell.
2. Grant that account write access to the checkout. Note it grants the **user**, not the
   Administrators group, which a filtered token cannot use:

   ```
   icacls C:\apps\fmlv-automated-data-flow /grant "ncc-ai1\ben:(OI)(CI)M" /T
   ```

   After this, `git pull` works from the VS Code terminal with no elevation at all.

Restarting the service still needs elevation after (2). **Rebooting the VM does the same
job** — the service is installed `SERVICE_AUTO_START`, so it comes back on the new code —
and a restart from `Start → Power → Restart` does not prompt for elevation. Check
`http://192.168.16.43:8000/runs` for a run in progress first.

---

## Two things that wasted an hour — 16 December 2026

### The app does not need Remote Desktop at all

`http://192.168.16.43:8000/` opens from any browser on the network. Triggering a run and
reading a review need nothing more than that, and the deploy VM's desktop was only ever
being used because nobody had said so.

Remote Desktop is for **deploying** — getting new code onto the server. That is the only
thing it is needed for.

### An unelevated shell says the application folder does not exist

In an ordinary, unelevated PowerShell on this VM:

```
> whoami
nationalcaravan\francis.doyle
> cd C:\apps\fmlv-automated-data-flow
cd : Cannot find path 'C:\apps\fmlv-automated-data-flow' because it does not exist.
> Test-Path C:\apps
False
```

**None of that means what it says.** The folder is there; the unelevated token cannot see
into it, and both commands report a refusal as an absence. `Test-Path` answers `False`
when it cannot reach a path, and `Set-Location` says *does not exist* rather than *access
is denied*. In the elevated shell, from the same account in the same session,
`cd C:\apps\fmlv-automated-data-flow` works immediately.

So this is not evidence that the server has been wiped, and not evidence that you are
signed in as the wrong account. It is the ordinary appearance of a shell that is not
elevated. Check the title bar for **Administrator:** before reading anything into it.

`ben` is the local account the server was built under, and signing in as him is not
necessary: the domain account elevates there perfectly well.

### The Kiwi dialog can be your laptop's, not the server's

PowerShell has been blocked on the laptop for a long time. If the Remote Desktop window
is not maximised it is easy to click your own taskbar's Start button, launch PowerShell
locally, and read the resulting Kiwi dialog as a new block on the server. **Maximise the
Remote Desktop window first**; then the Start button at the bottom of the screen is the
VM's.

### Deploying without elevation at all — available, unnecessary

If elevation ever does become unavailable, granting the signed-in account write access to
the one folder removes the need for it:

```
icacls C:\apps\fmlv-automated-data-flow /grant "nationalcaravan\francis.doyle:(OI)(CI)M" /T
```

`git pull` then runs unelevated, and the service restart is replaced by a reboot. It has
not been needed: the deploy of 17 December 2026 ran the documented way, elevated, in
under a minute.
