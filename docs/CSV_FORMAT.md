# Amazon Associates CSV Format

Guide to Amazon Associates report CSV formats and how to upload them.

## Getting Your Report from Amazon

### Step 1: Access Reports

1. Log in to [Amazon Associates Central](https://affiliate-program.amazon.com/)
2. Click on **Reports** in the top navigation
3. Select **Orders and Earnings**

### Step 2: Configure Report

**Date Range:**
- Select your desired date range
- For initial setup, use last 90 days
- For updates, use last 7-30 days

**Report Type:**
- **Order Report**: Best for detailed tracking
- **Earnings Summary**: Good for overview
- **By Link**: Best for matching to Merge links

**Columns to Include:**
- Date
- Link/Tracking ID (if available)
- Clicks
- Orders (or Items Ordered)
- Revenue (or Earnings)
- Commission (or Fees)

### Step 3: Download

1. Click **Generate Report** or **Download**
2. Format: **CSV** (not Excel)
3. Save to your computer

---

## Supported CSV Formats

Our system supports multiple Amazon report formats. Here are examples:

### Format 1: Standard Order Report

```csv
Date,Tracking ID,Clicks,Items Ordered,Ordered Items Sales,Affiliate Fees
2025-10-23,yourname-21,10,2,50.00,2.50
2025-10-22,yourname-21,15,3,75.00,3.75
2025-10-21,yourname-21,8,1,25.00,1.25
```

**Column Mapping:**
- `Date` → report_date
- `Tracking ID` → Used to match links
- `Clicks` → clicks
- `Items Ordered` → orders
- `Ordered Items Sales` → revenue
- `Affiliate Fees` → commission

### Format 2: Earnings Report

```csv
Date,Clicks,Orders,Revenue,Commission
2025-10-23,10,2,50.00,2.50
2025-10-22,15,3,75.00,3.75
2025-10-21,8,1,25.00,1.25
```

### Format 3: Detailed Report (German Market)

```csv
Datum,Klicks,Bestellungen,Umsatz,Provision
23.10.2025,10,2,"50,00 €","2,50 €"
22.10.2025,15,3,"75,00 €","3,75 €"
21.10.2025,8,1,"25,00 €","1,25 €"
```

**Notes:**
- German number format (comma as decimal separator)
- Currency symbols included
- Our parser handles both formats

### Format 4: Link-Level Report

```csv
Date,Link ID,Product ASIN,Clicks,Orders,Revenue,Commission
2025-10-23,abc123,B0D7W5CQQF,10,2,50.00,2.50
2025-10-23,def456,B08N5WRWNW,5,1,25.00,1.25
```

**Best format for Merge!**
- Includes Link ID for precise matching
- Includes ASIN for product identification

---

## Column Name Variations

Our CSV parser recognizes these column names:

### Date
- `Date`
- `Datum` (German)
- `日付` (Japanese)
- `Fecha` (Spanish)

### Clicks
- `Clicks`
- `Klicks` (German)
- `Total Clicks`

### Orders
- `Orders`
- `Bestellungen` (German)
- `Items Ordered`
- `Ordered Items`
- `Total Orders`

### Revenue
- `Revenue`
- `Umsatz` (German)
- `Earnings`
- `Sales`
- `Ordered Items Sales`
- `Total Revenue`

### Commission
- `Commission`
- `Provision` (German)
- `Affiliate Fees`
- `Fees`
- `Total Commission`

### Link/Tracking ID
- `Link ID`
- `Tracking ID`
- `Link`
- `Tag`

---

## Upload Methods

### Method 1: Via API (Recommended)

```bash
curl -X POST http://localhost:8000/api/v1/sync/upload-csv/user_12345 \
  -H "Content-Type: multipart/form-data" \
  -F "file=@amazon_report.csv"
```

**Response:**
```json
{
  "sync_id": 123,
  "user_id": "user_12345",
  "status": "in_progress",
  "task_id": "celery-task-id"
}
```

### Method 2: Via Python SDK

```python
import requests

url = "http://localhost:8000/api/v1/sync/upload-csv/user_12345"
files = {'file': open('amazon_report.csv', 'rb')}
response = requests.post(url, files=files)
print(response.json())
```

### Method 3: Via Frontend UI

```javascript
const formData = new FormData();
formData.append('file', fileInput.files[0]);

fetch(`/api/v1/sync/upload-csv/${userId}`, {
  method: 'POST',
  body: formData
})
.then(res => res.json())
.then(data => console.log('Upload successful:', data));
```

---

## CSV Requirements

### File Format
- **Encoding**: UTF-8 (preferred) or Latin-1
- **Line Endings**: LF (\n) or CRLF (\r\n)
- **Delimiter**: Comma (,)
- **Quotes**: Optional, used for fields containing commas
- **Header Row**: Required

### Data Requirements
- **Date Format**: Any standard format (YYYY-MM-DD, DD/MM/YYYY, MM/DD/YYYY, DD.MM.YYYY)
- **Numbers**: Can include currency symbols (€, $, £)
- **Decimal Separator**: Period (.) or comma (,)
- **Thousand Separator**: Optional

### File Size
- **Maximum**: 50 MB
- **Recommended**: < 10 MB for faster processing
- **Large files**: Split into multiple uploads

---

## Example Reports

### Minimal CSV (Works!)

```csv
Date,Clicks,Orders,Revenue,Commission
2025-10-23,10,2,50.00,2.50
```

### Complete CSV (Best!)

```csv
Date,Link ID,Product ASIN,Clicks,Orders,Items Ordered,Revenue Direct,Revenue Indirect,Commission Direct,Commission Indirect
2025-10-23,abc123,B0D7W5CQQF,20,3,5,52.10,10.00,2.10,0.50
2025-10-22,abc123,B0D7W5CQQF,15,2,3,35.00,5.00,1.40,0.25
```

---

## Troubleshooting

### Common Issues

**Issue: "No valid records found"**
- **Cause**: CSV header doesn't match expected columns
- **Fix**: Ensure at least Date, Clicks, Orders, Revenue, Commission columns
- **Example**: Rename "Verkäufe" to "Revenue"

**Issue: "Failed to parse date"**
- **Cause**: Unexpected date format
- **Fix**: Use ISO format YYYY-MM-DD
- **Example**: Change "23/10/2025" to "2025-10-23"

**Issue: "No links matched"**
- **Cause**: CSV doesn't include Link ID or ASIN
- **Fix**: Download "By Link" report type
- **Workaround**: Data will be imported but not linked to specific Merge links

**Issue: "Encoding error"**
- **Cause**: CSV uses non-UTF-8 encoding
- **Fix**: Save as UTF-8 in Excel: File → Save As → CSV UTF-8

### Validation

Before uploading, validate your CSV:

```bash
# Check encoding
file -I amazon_report.csv

# View first few lines
head -n 5 amazon_report.csv

# Count rows
wc -l amazon_report.csv
```

---

## Automatic Processing

Once uploaded, the system automatically:

1. ✅ **Parses CSV**: Reads and validates all rows
2. ✅ **Matches Links**: Finds corresponding Merge links by ASIN or tracking ID
3. ✅ **Creates Records**: Inserts new performance data
4. ✅ **Updates Existing**: Updates data for duplicate dates
5. ✅ **Calculates Metrics**: Computes conversion rate, EPC, AOV
6. ✅ **Aggregates Posts**: Rolls up link data to post level
7. ✅ **Sends Notification**: (Optional) Email confirmation

**Processing Time:**
- Small files (< 100 rows): ~5 seconds
- Medium files (100-1000 rows): ~30 seconds
- Large files (1000+ rows): ~2-5 minutes

---

## Best Practices

### Frequency
- **Daily**: Upload yesterday's data every morning
- **Weekly**: Upload once a week on Monday
- **Monthly**: Upload at end of month for reconciliation

### Data Quality
- **Always include header row**
- **No empty rows between data**
- **Consistent date format** within file
- **Include Link ID** when possible for accurate matching

### Organization
- **Name files** with date: `amazon_2025-10-23.csv`
- **Keep originals** for audit trail
- **Archive old files** after 90 days

### Performance
- **Compress large files** (gzip) before upload
- **Split very large files** into weekly chunks
- **Upload during off-peak hours** (2-6 AM)

---

## Alternative: API Integration (Future)

**Coming soon:** Direct API integration without CSV uploads

When available, the system will:
- Automatically fetch data from Amazon
- Sync every 24 hours
- No manual uploads needed

**Requirements:**
- Amazon Product Advertising API access
- Screen scraping permissions (or Amazon API)

---

## Sample Files

Download sample CSV files for testing:

**Sample 1: Minimal Data**
```csv
Date,Clicks,Orders,Revenue,Commission
2025-10-23,10,2,50.00,2.50
2025-10-22,15,3,75.00,3.75
2025-10-21,8,1,25.00,1.25
```

**Sample 2: With Link IDs**
```csv
Date,Link ID,Clicks,Orders,Revenue,Commission
2025-10-23,abc123,10,2,50.00,2.50
2025-10-23,def456,5,1,25.00,1.25
```

**Sample 3: Multi-Market**
```csv
Date,Market,Clicks,Orders,Revenue,Commission,Currency
2025-10-23,DE,10,2,50.00,2.50,EUR
2025-10-23,US,8,1,30.00,1.50,USD
```

---

## Getting Help

**CSV not working?**
1. Check format matches examples above
2. Validate using online CSV validator
3. Try sample files first
4. Contact support with error message

**Support:**
- Email: csv-support@merge.com
- Include: Error message + first 5 rows of your CSV

