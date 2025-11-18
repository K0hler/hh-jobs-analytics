from src.etl.load_to_db import deduplicate_records

records = [
    {'vacancy_id': '1', 'title': 'Job 1'},
    {'vacancy_id': '2', 'title': 'Job 2'},
    {'vacancy_id': '1', 'title': 'Job 1 duplicate'},
]

print("Original records:")
for r in records:
    print(r)

unique_records = deduplicate_records(records)

print("\nUnique records:")
for r in unique_records:
    print(r)

print(f'\nLength: {len(unique_records)}')