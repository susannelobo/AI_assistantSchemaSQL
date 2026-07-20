# schema_extractor.py
import sqlalchemy as sa
from sqlalchemy.engine import Engine

class SchemaExtractor:
    def __init__(self, database_url: str):
        # Using a fallback to sqlite if something goes wrong
        self.engine: Engine = sa.create_engine(database_url)
        self.inspector = sa.inspect(self.engine)

    def extract_schema_metadata(self) -> dict:
        schema_data = {}
        table_names = self.inspector.get_table_names()
        
        for table_name in table_names:
            columns = self.inspector.get_columns(table_name)
            pk_constraint = self.inspector.get_pk_constraint(table_name)
            pk = pk_constraint.get("constrained_columns", []) if pk_constraint else []
            fks = self.inspector.get_foreign_keys(table_name)
            
            schema_data[table_name] = {
                "columns": [
                    {"name": col["name"], "type": str(col["type"]), "nullable": col.get("nullable", True)}
                    for col in columns
                ],
                "primary_keys": pk,
                "foreign_keys": [
                    {
                        "constrained_columns": fk.get("constrained_columns", []), 
                        "referred_table": fk.get("referred_table"), 
                        "referred_columns": fk.get("referred_columns", [])
                    }
                    for fk in fks
                ]
            }
        return schema_data

    def format_schema_for_llm(self, schema_data: dict) -> str:
        lines = []
        for table, details in schema_data.items():
            lines.append(f"Table: {table}")
            lines.append("  Columns:")
            for col in details["columns"]:
                null_str = "NULL" if col["nullable"] else "NOT NULL"
                lines.append(f"    - {col['name']} ({col['type']}) {null_str}")
            if details["primary_keys"]:
                lines.append(f"  Primary Key: {', '.join(details['primary_keys'])}")
            for fk in details["foreign_keys"]:
                lines.append(f"  Foreign Key: {fk['constrained_columns']} -> {fk['referred_table']}({fk['referred_columns']})")
            lines.append("")
        return "\n".join(lines)