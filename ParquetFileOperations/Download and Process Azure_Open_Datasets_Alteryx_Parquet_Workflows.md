# Reading Microsoft Azure Open Datasets (Parquet) in Alteryx

## Overview

This document describes how to access and read **Microsoft Azure Open Datasets** stored as **Parquet files** from **Azure Blob Storage** using **Alteryx Designer** and the **Python Tool**.

The examples use the **US Population by County** dataset, which is hosted in a publicly accessible Azure Blob Storage container.

---

# Dataset Information

**Dataset:** US Population by County

**Microsoft Documentation**

https://learn.microsoft.com/en-us/azure/open-datasets/dataset-us-population-county

**Azure Open Datasets**

https://learn.microsoft.com/en-us/azure/open-datasets/

**Public Azure Storage Account**

```
Storage Account : azureopendatastorage
Container       : censusdatacontainer
```

**Dataset Location**

```
release/us_population_county/
```

Example Parquet file:

```
release/us_population_county/year=2000/part-00177-tid-926394737839939592-51ecde30-440a-40fd-9b41-831814678ab5-1919150.c000.snappy.parquet
```

---

# Prerequisites

- Alteryx Designer
- Python Tool
- Pandas
- PyArrow (required for reading Parquet files)

Verify that PyArrow is installed.

```python
import pyarrow
print(pyarrow.__version__)
```

---

# Container 1 - Get List of Parquet Files

## Objective

Retrieve all Parquet files available under the dataset folder.

## Alteryx Workflow

```
Python Tool
      │
      ▼
Browse
```

## Python Script

```python
import xml.etree.ElementTree as ET
from urllib.request import urlopen

import pandas as pd
from ayx import Alteryx

url = (
    "https://azureopendatastorage.blob.core.windows.net/"
    "censusdatacontainer"
    "?restype=container&comp=list"
    "&prefix=release/us_population_county/"
)

xml_data = urlopen(url).read()

root = ET.fromstring(xml_data)

files = []

for blob in root.findall(".//Blob"):

    name = blob.find("Name").text

    if name.endswith(".parquet"):

        files.append({
            "BlobPath": name
        })

df = pd.DataFrame(files)

Alteryx.write(df,1)
```

## Output

| BlobPath |
|----------|
| release/us_population_county/year=2000/part-00000...parquet |
| release/us_population_county/year=2000/part-00001...parquet |
| ... |

---

# Container 2 - Read One Parquet File

## Objective

Read a single Parquet file selected in Alteryx.

## Alteryx Workflow

```
Text Input
    │
    ▼
Python Tool
    │
    ▼
Browse
```

## Text Input

Create a field named **BlobPath**.

Example value

```
release/us_population_county/year=2000/part-00177-tid-926394737839939592-51ecde30-440a-40fd-9b41-831814678ab5-1919150.c000.snappy.parquet
```

## Python Script

```python
import pandas as pd
from ayx import Alteryx

input_df = Alteryx.read("#1")

blob_path = input_df.loc[0,"BlobPath"]

file_url = (
    "https://azureopendatastorage.blob.core.windows.net/"
    "censusdatacontainer/"
    + blob_path
)

df = pd.read_parquet(file_url)

Alteryx.write(df,1)
```

## Output

The Browse tool displays the records contained in the selected Parquet file.

---

# Container 3 - Read All Parquet Files

## Objective

Read every Parquet file available under the dataset folder and combine them into a single output.

## Alteryx Workflow

```
Python Tool
      │
      ▼
Browse
```

## Python Script

```python
import xml.etree.ElementTree as ET
from urllib.request import urlopen

import pandas as pd
from ayx import Alteryx

url = (
    "https://azureopendatastorage.blob.core.windows.net/"
    "censusdatacontainer"
    "?restype=container&comp=list"
    "&prefix=release/us_population_county/"
)

xml_data = urlopen(url).read()

root = ET.fromstring(xml_data)

dfs = []

for blob in root.findall(".//Blob"):

    blob_path = blob.find("Name").text

    if blob_path.endswith(".parquet"):

        file_url = (
            "https://azureopendatastorage.blob.core.windows.net/"
            "censusdatacontainer/"
            + blob_path
        )

        dfs.append(pd.read_parquet(file_url))

result = pd.concat(dfs, ignore_index=True)

Alteryx.write(result,1)
```

## Output

The Browse tool displays the combined records from every Parquet file in the dataset.

---

# Passing File Names from Alteryx

When reading individual files, Alteryx can supply the Blob path using a **Text Input**, **Input Data**, or any upstream tool.

Example input

| BlobPath |
|----------|
| release/us_population_county/year=2000/part-00177-...parquet |

Read the input in Python

```python
input_df = Alteryx.read("#1")

blob_path = input_df.loc[0,"BlobPath"]
```

Build the URL

```python
file_url = (
    "https://azureopendatastorage.blob.core.windows.net/"
    "censusdatacontainer/"
    + blob_path
)
```

---

# Dataset URL Structure

Azure Blob URL format

```
https://<storage-account>.blob.core.windows.net/<container>/<blob-path>
```

Example

```
https://azureopendatastorage.blob.core.windows.net/censusdatacontainer/release/us_population_county/year=2000/part-00177-tid-926394737839939592-51ecde30-440a-40fd-9b41-831814678ab5-1919150.c000.snappy.parquet
```

---

# Notes

- Azure Open Datasets are publicly accessible and do not require Azure credentials for anonymous read access.
- The examples use HTTPS URLs to access Parquet files directly.
- `pandas.read_parquet()` requires either **PyArrow** or **fastparquet**.
- The dataset is partitioned by year (`year=YYYY`), so each Parquet file resides within a year-specific folder.
- When passing filenames from Alteryx, provide the complete **BlobPath**, not just the Parquet filename.
- For large datasets, reading all Parquet files may require significant memory. Consider processing one partition (for example, one year) at a time if memory is limited.

---

# References

Microsoft Azure Open Datasets

https://learn.microsoft.com/en-us/azure/open-datasets/

US Population by County Dataset

https://learn.microsoft.com/en-us/azure/open-datasets/dataset-us-population-county

Azure Blob Storage REST API

https://learn.microsoft.com/en-us/rest/api/storageservices/blob-service-rest-api

Pandas Documentation

https://pandas.pydata.org/docs/

PyArrow Documentation

https://arrow.apache.org/docs/python/

Alteryx Python Tool

https://help.alteryx.com/current/en/designer/tools/developer/python-tool.html
