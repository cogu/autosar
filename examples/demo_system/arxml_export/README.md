# Use Case 1: ARXML Export

Generates AUTOSAR `.arxml` files from the shared [model/](../model/) into [output/](output/) for import into commercial AUTOSAR toolchains (e.g., Vector DaVinci).

## Scripts

* **[generate_xml_using_config.py](generate_xml_using_config.py)** (recommended): Loads namespaces, document splits, and behavior prefixes from [config.toml](config.toml).
* **[generate_xml_without_config.py](generate_xml_without_config.py)**: Produces the exact same ARXML files programmatically without a TOML config file.

## Running

From the repository root (using the project virtual environment):

```bash
python examples/demo_system/arxml_export/generate_xml_using_config.py
# or:
python examples/demo_system/arxml_export/generate_xml_without_config.py
```

Validate the generated ARXML against the AUTOSAR XSD schemas:

```bash
./validate_xml.sh -v examples/demo_system/arxml_export/output
```
