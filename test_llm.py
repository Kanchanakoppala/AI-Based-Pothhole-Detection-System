from llm_layer import explain_detection

fake = [{"confidence": 0.91, "severity": "High"},
        {"confidence": 0.74, "severity": "Medium"}]
print(explain_detection(fake))
