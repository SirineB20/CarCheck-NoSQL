from pathlib import Path

files = [
    Path("data/cassandra/vehicle_telemetry.csv"),
    *Path("data/neo4j/import").glob("*.csv")
]

for file in files:
    content = file.read_bytes()

    if content.startswith(b"\xef\xbb\xbf"):
        file.write_bytes(content[3:])
        print("BOM retiré :", file)

print("Préparation terminée.")