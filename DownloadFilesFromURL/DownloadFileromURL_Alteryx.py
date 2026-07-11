
from ayx import Package
#Package.installPackages(['pandas','numpy'])

from ayx import Alteryx
import os
import requests
import pandas as pd
from requests.exceptions import (
    HTTPError,
    ConnectionError,
    Timeout,
    RequestException
)

downloadStatus = []

# Read input
df = Alteryx.read("#1")

fileUrl = str(df["FileUrl"].iloc[0]).strip()
fileName = str(df["FileName"].iloc[0]).strip()
downloadPath = str(df["DownloadPath"].iloc[0]).strip()

try:
    # Validate inputs
    if not fileUrl:
        raise ValueError("File URL is empty.")

    if not fileName:
        raise ValueError("File name is empty.")

    if not downloadPath:
        raise ValueError("Download path is empty.")

    # Create directory if it doesn't exist
    os.makedirs(downloadPath, exist_ok=True)

    fullFilePath = os.path.join(downloadPath, fileName)

    # Download file
    with requests.get(
        fileUrl,
        stream=True,
        timeout=(15, 300),      # (connect timeout, read timeout)
        allow_redirects=True
    ) as response:

        response.raise_for_status()

        with open(fullFilePath, "wb") as f:
            for chunk in response.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)

    fileSize = os.path.getsize(fullFilePath)

    downloadStatus.append([
        fileUrl,
        fileName,
        downloadPath,
        "Success",
        f"Downloaded successfully. "
        f"HTTP {response.status_code}, "
        f"Content-Type: {response.headers.get('Content-Type','Unknown')}, "
        f"Size: {fileSize:,} bytes"
    ])

except HTTPError as ex:

    status = ex.response.status_code if ex.response else "Unknown"

    downloadStatus.append([
        fileUrl,
        fileName,
        downloadPath,
        "Failed",
        f"HTTP Error {status}: {str(ex)}"
    ])

except Timeout:

    downloadStatus.append([
        fileUrl,
        fileName,
        downloadPath,
        "Failed",
        "Download timed out."
    ])

except ConnectionError:

    downloadStatus.append([
        fileUrl,
        fileName,
        downloadPath,
        "Failed",
        "Unable to connect to the server."
    ])

except PermissionError:

    downloadStatus.append([
        fileUrl,
        fileName,
        downloadPath,
        "Failed",
        "Permission denied while writing the file."
    ])

except FileNotFoundError:

    downloadStatus.append([
        fileUrl,
        fileName,
        downloadPath,
        "Failed",
        "Download path does not exist."
    ])

except ValueError as ex:

    downloadStatus.append([
        fileUrl,
        fileName,
        downloadPath,
        "Failed",
        str(ex)
    ])

except RequestException as ex:

    downloadStatus.append([
        fileUrl,
        fileName,
        downloadPath,
        "Failed",
        f"Request failed: {str(ex)[:255]}"
    ])

except Exception as ex:

    # Remove partially downloaded file if it exists
    try:
        if os.path.exists(fullFilePath):
            os.remove(fullFilePath)
    except:
        pass

    downloadStatus.append([
        fileUrl,
        fileName,
        downloadPath,
        "Failed",
        str(ex)[:255]
    ])

# Output
output = pd.DataFrame(
    downloadStatus,
    columns=[
        "FileURL",
        "FileName",
        "DownloadPath",
        "Status",
        "Message"
    ]
)

Alteryx.write(output, 1)