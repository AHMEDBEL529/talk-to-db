# Talk-to-DB: Querying Databases Using Natural Language

Interact with a MySQL database on **AWS RDS** using natural language queries translated into SQL via **LangChain** and **Azure OpenAI**, with cloud infrastructure provisioned by **AWS CDK (Python)**.

![Pipeline Schema](images/pipeline-schema.png)

## Project Structure

```text
.
├── app.py                              # AWS CDK entrypoint
├── talk_to_db/
│   └── talk_to_db_stack.py             # CDK stack: VPC, Security Group, and RDS MySQL 8 instance
├── ask_db.py                           # Interactive CLI: introspects schema -> NL-to-SQL -> Pandas table
├── tests/unit/
│   └── test_talk_to_db_stack.py        # CDK unit tests
├── images/
│   └── pipeline-schema.png             # Pipeline architecture diagram
├── .env.example                        # Example environment variables
├── requirements.txt                    # Runtime & CDK dependencies
└── requirements-dev.txt                # Test dependencies
```

## Prerequisites

- Python 3.9+
- [AWS CDK CLI](https://docs.aws.amazon.com/cdk/v2/guide/cli.html) (`npm install -g aws-cdk`) & configured AWS credentials
- MySQL CLI client (`mysql`) for loading the sample dataset
- An **Azure OpenAI** resource with a chat model deployment (e.g., `gpt-4o-mini`)

## Quick Start

### 1. Clone and Set Up Virtual Environment

```bash
git clone https://github.com/AHMEDBEL529/talk-to-db.git
cd talk-to-db

python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Configure Environment Variables

```bash
cp .env.example .env
# Edit .env with your DB_PASSWORD and Azure OpenAI credentials, then export:
set -a && source .env && set +a
```

### 3. Deploy AWS RDS with CDK

```bash
cdk bootstrap
cdk deploy
```

Copy the `DBInstanceEndpoint` output into your `.env` as `DB_HOST` and re-export it.

### 4. Load the Sample `employees` Database

Download the official [MySQL Employee Sample Database](https://dev.mysql.com/doc/employee/en/employees-installation.html) and load it into RDS:

```bash
mysql -h "$DB_HOST" -P 3306 -u "$DB_USER" -p -t < employees.sql
```

### 5. Query the Database in Natural Language

```bash
python ask_db.py
```

Enter a question in plain English to generate the SQL query, execute it against MySQL, and view the results as a formatted DataFrame.

## Clean Up

Destroy the AWS CDK stack when finished to avoid ongoing RDS charges:

```bash
cdk destroy
```

## Security Notes

- For demo simplicity, the CDK stack creates a publicly accessible RDS instance with port `3306` open to `0.0.0.0/0` and executes LLM-generated SQL directly.
- For production use, place RDS in private subnets (or restrict the security group CIDR), manage credentials via AWS Secrets Manager, and use a read-only database user.
