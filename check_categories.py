from scraper.olx_scraper import CATEGORIES

print(f"Total categories: {len(CATEGORIES)}")
print(f"Total queries: {sum(len(v) for v in CATEGORIES.values())}")
print("\nCategories:")
for cat, queries in CATEGORIES.items():
    print(f"  {cat}: {len(queries)} queries")
