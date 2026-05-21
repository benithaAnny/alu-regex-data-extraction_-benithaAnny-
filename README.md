# ALU Regex Data Extraction

A Python utility that uses regular expressions to extract structured data from unstructured text files.

## Project Structure

```
alu-regex-data-extraction_GithubUsername/
├── input/
│   └── raw-text.txt          # Sample input with mixed real-world data
├── src/
│   └── main.py               # Extraction script
├── output/
│   └── sample-output.json    # Extracted results in JSON
└── README.md
```

## Data Types Extracted

| # | Type | Description |
|---|------|-------------|
| 1 | **Email addresses** | All valid emails + ALU-specific domain tagging |
| 2 | **Phone numbers** | International and local formats |
| 3 | **Credit card numbers** | Visa, MasterCard, Amex, Discover |
| 4 | **Currency amounts** | `$` prefixed and `USD` prefixed values |

## Regex Patterns

### 1. Email Addresses
```python
# General
r'\b[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}\b'

# ALU Official
r'\b[A-Za-z0-9._%+\-]+@alueducation\.com\b'

# ALU Alumni
r'\b[A-Za-z0-9._%+\-]+@alumni\.alueducation\.com\b'

# ALU SI
r'\b[A-Za-z0-9._%+\-]+@si\.alueducation\.com\b'
```

### 2. Phone Numbers
```python
r'(?:\+\d{1,3}[\s\-]?)?(?:\(\d{1,4}\)[\s\-]?)?\d{1,4}[\s\-]\d{2,4}(?:[\s\-]\d{2,4})+'
```
Matches international formats (`+250 788 123 456`) and local formats (`555-867-5309`, `(415) 123-4567`).

### 3. Credit Card Numbers
```python
r'\b(?:
  4\d{3}[\s\-]\d{4}[\s\-]\d{4}[\s\-]\d{4}        # Visa (16-digit)
  |5[1-5]\d{2}[\s\-]\d{4}[\s\-]\d{4}[\s\-]\d{4}  # MasterCard (16-digit)
  |3[47]\d{2}[\s\-]\d{6}[\s\-]\d{5}               # Amex (15-digit)
  |6011[\s\-]?\d{4}[\s\-]?\d{4}[\s\-]?\d{4}       # Discover (16-digit)
)\b'
```

### 4. Currency Amounts
```python
r'(?:\bUSD\s?\d{1,3}(?:,\d{3})*(?:\.\d{2})?|\$\d{1,3}(?:,\d{3})*(?:\.\d{2})?)'
```
Matches `$15,000.00`, `$7,500`, `USD 120.00`, `$1,234,567.89`.

## ALU-Specific Email Validation

The extractor tags every found email into one of four buckets:

| Bucket | Domain | Example |
|--------|--------|---------|
| `alu_official` | `@alueducation.com` | `admissions@alueducation.com` |
| `alu_alumni` | `@alumni.alueducation.com` | `network@alumni.alueducation.com` |
| `alu_si` | `@si.alueducation.com` | `si-support@si.alueducation.com` |
| `external` | anything else | `jane.smith@gmail.com` |

## Running the Script

**Requirements:** Python 3.7+ (uses only the standard library — `re`, `json`, `pathlib`)

```bash
# From the project root
python src/main.py
```

Results are printed to the console and saved to `output/sample-output.json`.

## Sample Output (truncated)

```json
{
  "extraction_results": {
    "emails": {
      "alu_official": ["admissions@alueducation.com", "finance@alueducation.com"],
      "alu_alumni":   ["network@alumni.alueducation.com"],
      "alu_si":       ["si-support@si.alueducation.com"],
      "external":     ["jane.smith@gmail.com"],
      "total": 10
    },
    "credit_cards": {
      "matches": [
        {"number": "4111 1111 1111 1111", "type": "Visa"},
        {"number": "5500-0000-0000-0004", "type": "MasterCard"}
      ]
    }
  },
  "summary": {
    "total_emails": 10,
    "alu_official_emails": 4,
    "alu_alumni_emails": 2,
    "alu_si_emails": 1,
    "external_emails": 3,
    "total_phones": 11,
    "total_credit_cards": 5,
    "total_currency": 11
  }
}
```
