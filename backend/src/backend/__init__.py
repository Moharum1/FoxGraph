from GraphSystem import AddNode
import json

def main() -> None:
    schema = AddNode.JsonSchema()
    print("Working")
    print(json.dumps(schema, indent=4))

if __name__ == "__main__":
    main()