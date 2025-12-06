import sys
import os

# Add project root to python path
sys.path.append(os.getcwd())

from src.agents.delivery import DeliveryAgent

def test_delivery():
    agent = DeliveryAgent()
    output_path = agent.run()
    print(f"Digest generated: {output_path}")

if __name__ == "__main__":
    test_delivery()
