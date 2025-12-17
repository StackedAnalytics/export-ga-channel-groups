# GA4 Marketing Channel Groups Export Tool

Export marketing channel group configurations from Google Analytics 4 properties using the Google Analytics Admin API.

## Overview

This tool allows you to programmatically retrieve and export marketing channel group configurations from GA4 properties, including all rules, conditions, and logic (AND/OR/NOT expressions).

## Features

- 🔐 OAuth 2.0 authentication using your Google account
- 📊 Export channel groups to CSV for easy viewing in Google Sheets
- 📝 Export channel groups to JSON for programmatic use
- 🔍 Detailed console output showing all rules and conditions
- ✅ Supports both system-defined and custom channel groups

## Prerequisites

- Python 3.7+
- Access to a GA4 property (at least Viewer role)
- A Google Cloud Project with the Google Analytics Admin API enabled
- OAuth 2.0 credentials (Client ID and Client Secret)

## Setup

### 1. Install uv (if you haven't already)

```bash
# macOS/Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# Windows
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
```

### 2. Clone this repository

```bash
git clone <your-repo-url>
cd <repo-name>
```

### 3. Install dependencies

```bash
uv add google-analytics-admin google-auth-oauthlib google-auth-httplib2
```

### 4. Set up Google Cloud OAuth credentials

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select an existing one
3. Enable the **Google Analytics Admin API**:
   - Navigate to "APIs & Services" > "Library"
   - Search for "Google Analytics Admin API"
   - Click "Enable"
4. Create OAuth 2.0 credentials:
   - Go to "APIs & Services" > "Credentials"
   - Click "Create Credentials" > "OAuth client ID"
   - Application type: **Desktop app**
   - Download the credentials JSON file
5. Save the downloaded file as `client_secret.json` in the project directory

### 5. Run the script

Run the script with your GA4 property ID:

```bash
uv run main.py YOUR_PROPERTY_ID
```

You can find your property ID in GA4: Admin > Property Settings

**Optional:** Specify a custom output filename prefix:

```bash
uv run main.py YOUR_PROPERTY_ID --output-prefix client-name
```

This will create `client-name.csv` and `client-name.json` instead of the default filenames.

On first run:
1. A browser window will open asking you to authenticate
2. Log in with your Google account that has access to the GA4 property
3. Grant the necessary permissions
4. The tool will save your credentials in `token.json` for future runs

### Command Line Arguments

```
usage: main.py [-h] [--output-prefix OUTPUT_PREFIX] property_id

Export GA4 marketing channel groups to CSV and JSON

positional arguments:
  property_id           GA4 Property ID (numeric only, without "properties/" prefix)

optional arguments:
  -h, --help            show this help message and exit
  --output-prefix OUTPUT_PREFIX
                        Prefix for output files (default: channel_groups)

Examples:
  main.py 123456789
  main.py 123456789 --output-prefix client-name
```

## Output Files

The script generates three types of output:

### 1. Console Output
Detailed view of all channel groups with their complete rule configurations, printed to the terminal.

### 2. CSV Export (`channel_groups.csv`)
Spreadsheet-friendly format with columns:
- Channel Group Name
- System Defined (True/False)
- Rule #
- Rule Name
- Rule Details

**Import to Google Sheets:** Simply drag and drop the CSV file into a new Google Sheet.

### 3. JSON Export (`channel_groups.json`)
Machine-readable format containing the complete channel group structure for programmatic use.

## Files in This Repo

- `main.py` - Main script
- `client_secret.json` - Your OAuth credentials (⚠️ **DO NOT COMMIT**)
- `token.json` - Your authentication token (⚠️ **DO NOT COMMIT**)
- `.gitignore` - Ensures sensitive files aren't committed
- `README.md` - This file

## Security Notes

⚠️ **Important:** Never commit `client_secret.json` or `token.json` to version control. These files contain sensitive authentication information.

The included `.gitignore` file prevents these files from being committed.

## Permissions Required

Your Google account needs at least **Viewer** access to the GA4 property to read channel groups. Higher permissions (Analyst, Editor, Administrator) also work but are not required for read-only operations.

## Troubleshooting

### "Access blocked: This app's request is invalid"
- Make sure your OAuth client is configured as a "Desktop app"
- Verify the redirect URI is set to `http://localhost`

### "403 The caller does not have permission"
- Verify you have at least Viewer access to the GA4 property
- Make sure the Google Analytics Admin API is enabled in your GCP project

### "redirect_uri_mismatch"
- In Google Cloud Console, add `http://localhost` to your OAuth client's "Authorized redirect URIs"

## Contributing

Feel free to open issues or submit pull requests!

## License

MIT License - feel free to use and modify as needed.

## Acknowledgments

Built with the [Google Analytics Admin API](https://developers.google.com/analytics/devguides/config/admin/v1) and authenticated using OAuth 2.0.