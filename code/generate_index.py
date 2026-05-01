"""
Generate Index.md from markdown files in data/
Scans all .md files and creates a descriptive index with relative paths.
"""
from pathlib import Path

def generate_index():
    """Scan data/ and generate Index.md"""
    data_dir = Path("data")
    index_entries = []
    
    # Map domain to category
    domains = {
        "claude": "Claude AI Platform",
        "hackerrank": "HackerRank Platform",
        "visa": "Visa Services"
    }
    
    for domain in domains.keys():
        domain_path = data_dir / domain
        if not domain_path.exists():
            continue
            
        index_entries.append(f"\n## {domains[domain]}\n")
        
        # Recursively find all .md files
        md_files = sorted(domain_path.rglob("*.md"))
        for md_file in md_files:
            rel_path = md_file.relative_to(data_dir)
            # Extract title from filename (convert hyphens to spaces, remove ID prefix)
            filename = md_file.stem
            title = filename.split("-", 1)[-1].replace("-", " ").title()
            
            index_entries.append(f"- [{title}]({rel_path})\n")
    
    # Write Index.md
    with open(data_dir / "Index.md", "w", encoding="utf-8") as f:
        f.write("# Knowledge Base Index\n")
        f.write("Complete listing of all support documentation.\n")
        f.write("\n**Last updated:** Auto-generated\n")
        f.write("".join(index_entries))
    
    print(f"[OK] Generated data/Index.md with {len(md_files)} documents") # type: ignore

if __name__ == "__main__":
    generate_index()
