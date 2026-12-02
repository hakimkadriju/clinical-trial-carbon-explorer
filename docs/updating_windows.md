# Update your existing TrialGreenifier installation on Windows

These instructions assume the working application is in `C:\Users\hakim\TrialGreenifier`.

1. In the PowerShell window where Flask is running, press **Ctrl+C**.
2. Open the [GitHub repository](https://github.com/hakimkadriju/clinical-trial-carbon-explorer), click **Code → Download ZIP**, then extract it to a different temporary folder.
3. Open the extracted folder that contains `app.py`. Copy its **contents** into `C:\Users\hakim\TrialGreenifier`. Choose **Replace the files in the destination** when prompted. Copy the contents, rather than placing the whole extracted folder inside the existing project.
4. Preserve your existing `.venv` folder, `.env` file (if configured), and `instance` folder. They are not included in the repository ZIP. Do not delete the working project folder or its database before copying.
5. In PowerShell, run:

```powershell
cd "C:\Users\hakim\TrialGreenifier"
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m flask --app app run
```

6. Open http://127.0.0.1:5000 or http://localhost:5000. Press **Ctrl+F5** in the browser to reload the updated CSS and JavaScript.

There is no need to recreate the environment or run `init-demo` again. Existing data stays compatible. If using an existing MySQL connection, retain its `.env` settings.

## Check the new features

- On the homepage, press either example-code button. The search field fills with a code such as `ONC-001`; press **Go**.
- Search uses study codes only. Searching an indication such as `Oncology` returns no studies unless that word is literally part of a stored study code.
- Study codes in the interface and CSV no longer display the internal `MOCK-` prefix.
- A single study's results include grouped bars for each emission category, one green shade per reporting year. All actual years appear, rather than an assumed three-year period.
- Open a study's detail page to see the full study's grouped chart. Phase/category/year filters on search results narrow that result chart.
- Click **View chart values** for the numerical matrix behind the grouped bars.
