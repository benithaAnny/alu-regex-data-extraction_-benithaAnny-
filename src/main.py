
import re
import json
import os
from pathlib import Path


PATTERNS = {

    
    "emails": {
        "all": re.compile(
            r'\b[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}\b'
        ),
        "alu_official": re.compile(
            r'\b[A-Za-z0-9._%+\-]+@alueducation\.com\b'
        ),
        "alu_alumni": re.compile(
            r'\b[A-Za-z0-9._%+\-]+@alumni\.alueducation\.com\b'
        ),
        "alu_si": re.compile(
            r'\b[A-Za-z0-9._%+\-]+@si\.alueducation\.com\b'
        ),
    },

    
    "phones": re.compile(
        r'(?:\+\d{1,3}[\s\-]?)?'          
        r'(?:\(\d{1,4}\)[\s\-]?)?'        
        r'\d{1,4}'                          
        r'[\s\-]\d{2,4}'                   
        r'(?:[\s\-]\d{2,4})+'             
    ),

    
    "credit_cards": re.compile(
        r'\b(?:'
        r'4\d{3}[\s\-]\d{4}[\s\-]\d{4}[\s\-]\d{4}'   
        r'|5[1-5]\d{2}[\s\-]\d{4}[\s\-]\d{4}[\s\-]\d{4}'  
        r'|3[47]\d{2}[\s\-]\d{6}[\s\-]\d{5}'           
        r'|6011[\s\-]?\d{4}[\s\-]?\d{4}[\s\-]?\d{4}'  
        r')\b'
    ),

    
    "currency": re.compile(
        r'(?:\bUSD\s?\d{1,3}(?:,\d{3})*(?:\.\d{2})?'  
        r'|\$\d{1,3}(?:,\d{3})*(?:\.\d{2})?)'          
    ),
}



def extract_emails(text: str) -> dict:
    """Extract all emails, then tag ALU-specific ones."""
    all_emails = PATTERNS["emails"]["all"].findall(text)

    # Deduplicate while preserving order
    seen = set()
    unique_emails = []
    for e in all_emails:
        if e.lower() not in seen:
            seen.add(e.lower())
            unique_emails.append(e)

    alu_official  = [e for e in unique_emails if PATTERNS["emails"]["alu_official"].match(e)]
    alu_alumni    = [e for e in unique_emails if PATTERNS["emails"]["alu_alumni"].match(e)]
    alu_si        = [e for e in unique_emails if PATTERNS["emails"]["alu_si"].match(e)]
    external      = [e for e in unique_emails
                     if not re.search(r'@(?:alumni\.|si\.)?alueducation\.com$', e, re.I)]

    return {
        "all":          unique_emails,
        "alu_official": alu_official,
        "alu_alumni":   alu_alumni,
        "alu_si":       alu_si,
        "external":     external,
        "total":        len(unique_emails),
    }


def extract_phones(text: str) -> dict:
    matches = PATTERNS["phones"].findall(text)
    # Strip and deduplicate
    unique = list(dict.fromkeys(m.strip() for m in matches if len(re.sub(r'\D', '', m)) >= 7))
    return {"matches": unique, "total": len(unique)}


def extract_credit_cards(text: str) -> dict:
    raw = PATTERNS["credit_cards"].findall(text)
    unique = list(dict.fromkeys(m.strip() for m in raw))

    def card_type(num: str) -> str:
        digits = re.sub(r'\D', '', num)
        if digits.startswith('4'):          return "Visa"
        if digits[:2] in [str(x) for x in range(51, 56)]: return "MasterCard"
        if digits[:2] in ('34', '37'):      return "American Express"
        if digits.startswith('6011'):       return "Discover"
        return "Unknown"

    annotated = [{"number": n, "type": card_type(n)} for n in unique]
    return {"matches": annotated, "total": len(annotated)}


def extract_currency(text: str) -> dict:
    matches = PATTERNS["currency"].findall(text)
    unique = list(dict.fromkeys(m.strip() for m in matches))
    return {"matches": unique, "total": len(unique)}




def main():
    base_dir   = Path(__file__).parent.parent
    input_file = base_dir / "input" / "raw-text.txt"
    output_dir = base_dir / "output"
    output_dir.mkdir(exist_ok=True)

   

    text = input_file.read_text(encoding="utf-8")

    results = {
        "source_file": str(input_file),
        "extraction_results": {
            "emails":       extract_emails(text),
            "phones":       extract_phones(text),
            "credit_cards": extract_credit_cards(text),
            "currency":     extract_currency(text),
        },
        "summary": {}
    }

    
    er = results["extraction_results"]
    results["summary"] = {
        "total_emails":        er["emails"]["total"],
        "alu_official_emails": len(er["emails"]["alu_official"]),
        "alu_alumni_emails":   len(er["emails"]["alu_alumni"]),
        "alu_si_emails":       len(er["emails"]["alu_si"]),
        "external_emails":     len(er["emails"]["external"]),
        "total_phones":        er["phones"]["total"],
        "total_credit_cards":  er["credit_cards"]["total"],
        "total_currency":      er["currency"]["total"],
    }

    
    s = results["summary"]
    print(f"   Emails found         : {s['total_emails']}")
    print(f"    ALU Official         : {s['alu_official_emails']}")
    print(f"    ALU Alumni           : {s['alu_alumni_emails']}")
    print(f"    ALU SI               : {s['alu_si_emails']}")
    print(f"    External             : {s['external_emails']}")
    print(f"   Phone numbers found  : {s['total_phones']}")
    print(f"  Credit cards found   : {s['total_credit_cards']}")
    print(f"   Currency amounts     : {s['total_currency']}")
    print()

    
    output_file = output_dir / "sample-output.json"
    output_file.write_text(
        json.dumps(results, indent=2, ensure_ascii=False),
        encoding="utf-8"
    )
    

    return results


if __name__ == "__main__":
    main()
