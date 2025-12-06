#!/usr/bin/env python
"""Test email sending functionality"""
import sys
import os
sys.path.append(os.getcwd())

import logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

print("=== Testing Email Delivery ===\n", flush=True)

from src.agents.delivery import DeliveryAgent

agent = DeliveryAgent()

# Test sending the current digest
print("Generating and sending digest...\n", flush=True)
agent.run(send_email=True)

print("\n✓ Check your email at hungngoluutan@gmail.com!", flush=True)
