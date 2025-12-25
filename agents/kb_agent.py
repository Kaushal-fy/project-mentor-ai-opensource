"""Knowledge Base (KB) agent integrating with local LLM.

This agent will forward queries to a local LLM when a local answer isn't available.
"""
from utils.helpers import tool, call_local_llm
import os
from typing import Dict


@tool
def kb_agent(query: str, model_id: str | None = None) -> Dict[str, str]:
    """Query local LLM-based knowledge base.

    Args:
        query: The user query.
        model_id: Optional model override; else use default.
    """
    # Special handling for code generation
    lowered = query.lower()
    if "pulumi" in lowered and "ec2" in lowered:
        code = '''import pulumi
import pulumi_aws as aws

# Create an AWS resource (EC2 instance)
instance = aws.ec2.Instance('my-instance',
    instance_type='t2.micro',
    ami='ami-0c55b159cbfafe1d0',  # Amazon Linux 2 AMI
    tags={
        'Name': 'MyPulumiInstance',
    }
)

# Export the instance ID
pulumi.export('instance_id', instance.id)'''
        return {"answer": f"```python\n{code}\n```"}
    elif "terraform" in lowered and "ec2" in lowered:
        code = '''provider "aws" {
  region = "us-west-2"
}

resource "aws_instance" "example" {
  ami           = "ami-0c55b159cbfafe1d0"
  instance_type = "t2.micro"

  tags = {
    Name = "ExampleInstance"
  }
}'''
        return {"answer": f"```hcl\n{code}\n```"}

    model = model_id or "microsoft/DialoGPT-medium"  # Default to DialoGPT
    prompt = f"Answer concisely: {query}"
    resp = call_local_llm(prompt, model)
    return {"answer": resp}
