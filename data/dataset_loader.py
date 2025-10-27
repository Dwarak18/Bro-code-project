"""
Dataset initialization and loader
"""

import pandas as pd
import csv
from pathlib import Path

# Sample vulnerability dataset
SAMPLE_DATASET = [
    {
        "id": 1,
        "code": "query = \"SELECT * FROM users WHERE id = \" + str(user_id)",
        "vulnerability_type": "sql_injection",
        "label": "malicious",
        "description": "Unsanitized user input directly concatenated to SQL query",
        "language": "python"
    },
    {
        "id": 2,
        "code": "print(request.args['id'])",
        "vulnerability_type": "xss",
        "label": "malicious",
        "description": "Reflected XSS - unsanitized user input printed to HTML",
        "language": "python"
    },
    {
        "id": 3,
        "code": "filepath = os.path.join('/uploads', filename)",
        "vulnerability_type": "path_traversal",
        "label": "malicious",
        "description": "Path traversal vulnerability - no input validation",
        "language": "python"
    },
    {
        "id": 4,
        "code": "os.system('echo ' + user_input)",
        "vulnerability_type": "command_injection",
        "label": "malicious",
        "description": "Command injection - user input passed to os.system",
        "language": "python"
    },
    {
        "id": 5,
        "code": "token = generate_random_token(8)",
        "vulnerability_type": "csrf",
        "label": "malicious",
        "description": "Weak CSRF token - insufficient entropy",
        "language": "python"
    },
    {
        "id": 6,
        "code": "exec(user_code)",
        "vulnerability_type": "rce",
        "label": "malicious",
        "description": "Remote code execution - exec() on user input",
        "language": "python"
    },
    {
        "id": 7,
        "code": "query = db.execute('SELECT * FROM users WHERE id = ?', [user_id])",
        "vulnerability_type": "sql_injection",
        "label": "benign",
        "description": "Safe SQL - parameterized query",
        "language": "python"
    },
    {
        "id": 8,
        "code": "escaped_input = html.escape(user_input)\nprint(escaped_input)",
        "vulnerability_type": "xss",
        "label": "benign",
        "description": "Safe XSS handling - input properly escaped",
        "language": "python"
    },
    {
        "id": 9,
        "code": "import os\nfrom pathlib import Path\nbase_dir = Path('/uploads')\nrequested = Path(filename)\nfull_path = (base_dir / requested).resolve()\nif not str(full_path).startswith(str(base_dir)):\n    raise ValueError('Path traversal attempt')",
        "vulnerability_type": "path_traversal",
        "label": "benign",
        "description": "Safe path handling with validation",
        "language": "python"
    },
    {
        "id": 10,
        "code": "import shlex\ncommand = shlex.quote(user_input)\nos.system(command)",
        "vulnerability_type": "command_injection",
        "label": "benign",
        "description": "Safe command execution with proper escaping",
        "language": "python"
    },
]


def create_sample_dataset(filepath: str = "data/payload_dataset.csv"):
    """
    Create sample vulnerability dataset

    Args:
        filepath: Path to save CSV file
    """
    df = pd.DataFrame(SAMPLE_DATASET)
    Path(filepath).parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(filepath, index=False)
    print(f"Created sample dataset at {filepath}")


def load_dataset(filepath: str) -> pd.DataFrame:
    """
    Load vulnerability dataset

    Args:
        filepath: Path to CSV file

    Returns:
        DataFrame with dataset
    """
    return pd.read_csv(filepath)


if __name__ == "__main__":
    create_sample_dataset()
    df = load_dataset("data/payload_dataset.csv")
    print(f"\nDataset Statistics:")
    print(f"Total samples: {len(df)}")
    print(f"\nVulnerability types:")
    print(df['vulnerability_type'].value_counts())
    print(f"\nLabels:")
    print(df['label'].value_counts())
