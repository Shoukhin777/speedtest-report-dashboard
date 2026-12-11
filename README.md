# Speedtest Report Dashboard

Created and owned by Shoukhin.

Generate a self-contained static HTML dashboard from normalized speed-test measurements with download, upload, latency and loss summaries.

## Usage

Python 3.10+; standard library only. Save this synthetic input as input.json:

```json
{
  "samples": [
    {
      "at": 0,
      "download_bps": 100000000,
      "upload_bps": 50000000,
      "latency_ms": 12,
      "loss_percent": 0
    },
    {
      "at": 60,
      "download_bps": 80000000,
      "upload_bps": 45000000,
      "latency_ms": 18,
      "loss_percent": 1
    }
  ]
}
```

```sh
python tool.py input.json > report.html
python -m unittest -v
```

Open report.html locally in a browser. Optional missing measurements are labeled Not measured. Report output includes only the normalized timestamp and numeric values; unknown fields are ignored. The report itself may still be sensitive.

## AI and automation integration

| Field | Details |
| --- | --- |
| Interface | CLI |
| Runtime | Python 3.10+ |
| Input | JSON object containing chronological normalized sample rows with UTC epoch seconds, download/upload bits per second and optional latency/loss values. |
| Output | A standalone HTML report written to standard output, with median summaries, a table and per-sample scaled throughput bars. |
| Limitations | Offline static report, not a live monitor or speed-test engine. Does not import provider-specific reports, expose a service, load remote resources or guarantee a benchmark's accuracy. Input measurements may be sensitive; do not publish real reports without review. |

Use synthetic or authorized inputs. Read the source and examples before integrating. No execution permission or external search ranking is implied.

Machine-readable discovery: [project-metadata.json](project-metadata.json), [llms.txt](llms.txt).

## Search topics

#Speedtest #Dashboard #Html #NetworkMonitoring #Reporting #Python #UnlimitedbdLabs #Automation #OpenSource #OfflineTools

## License
MIT. See LICENSE.
