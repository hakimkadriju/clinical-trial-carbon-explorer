# Update neXtrial on Windows with GitHub Desktop

Use the repository folder already connected to GitHub Desktop. Its folder name can remain TrialGreenifier or TrialGreenifier-Git; renaming the website does not require renaming your folders.

1. In the PowerShell window running Flask, press **Ctrl+C** to stop it.
2. Open **GitHub Desktop**. Select **clinical-trial-carbon-explorer** under **Current repository**, and **main** under **Current branch**.
3. Click **Fetch origin**. If **Pull origin** appears, click it and wait until it finishes. If it says the branch is up to date, there is nothing further to pull. If Desktop reports conflicting local changes, stop and resolve those before continuing; do not discard files blindly.
4. In GitHub Desktop, choose **Repository → Show in Explorer**. This is the updated project folder. Click File Explorer's address bar, type `powershell`, then press Enter to open PowerShell in that exact folder.
5. Start the website with your existing virtual environment:

```powershell
.\.venv\Scripts\python.exe -m flask --app app run --debug
```

If you previously used the independent SQLite demo and have no `.env` selecting it, use:

```powershell
$env:DB_BACKEND="sqlite"
.\.venv\Scripts\python.exe -m flask --app app run --debug
```

Keep your existing MySQL `.env` settings if you use MySQL instead.

6. Open http://127.0.0.1:5000 and press **Ctrl+F5** to refresh cached styles. The header should show the green X/loop icon and **neXtrial**. Check About and the browser tab as well.

This branding update adds no Python dependencies and requires no database import, new virtual environment or `init-demo`. Keep `.venv`, `.env` and `instance` in place. Do not extract a fresh ZIP over the GitHub Desktop checkout.

For future updates, repeat the same steps. Only install requirements again if a future update changes them:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

`--debug` is for development on your own computer. The website remains at the same local address; changing the brand does not register a public domain.
